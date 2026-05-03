#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3D卡通摆件小工具 - 主程序入口
功能：将照片一键转换为3D卡通摆件，支持实时预览和参数调节
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import threading
from pathlib import Path
import numpy as np
from PIL import Image, ImageTk

# 导入核心模块
from core.image_processor import ImageProcessor
from core.cartoonizer import Cartoonizer
from core.model_generator import ModelGenerator
from core.preview_window import PreviewWindow
from utils.config import Config
from utils.logger import Logger


class Cartoon3DApp:
    """3D卡通摆件小工具主应用类"""
    
    def __init__(self):
        """初始化应用"""
        self.config = Config()
        self.logger = Logger()
        
        # 初始化核心处理器
        self.image_processor = ImageProcessor()
        self.cartoonizer = Cartoonizer()
        self.model_generator = ModelGenerator()
        self.preview_window = None
        
        # 当前状态
        self.current_image = None
        self.current_cartoon = None
        self.current_model = None
        self.batch_images = []
        
        # 创建GUI
        self.create_gui()
        
    def create_gui(self):
        """创建图形用户界面"""
        self.root = tk.Tk()
        self.root.title("3D卡通摆件小工具")
        self.root.geometry("1200x800")
        self.root.resizable(True, True)
        
        # 设置主题
        style = ttk.Style()
        style.theme_use('clam')
        
        # 创建主框架
        self.main_frame = ttk.Frame(self.root, padding="10")
        self.main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        self.main_frame.columnconfigure(1, weight=1)
        self.main_frame.rowconfigure(1, weight=1)
        
        # 创建左侧控制面板
        self.create_control_panel()
        
        # 创建中间预览区域
        self.create_preview_area()
        
        # 创建右侧参数调节面板
        self.create_parameter_panel()
        
        # 创建状态栏
        self.create_status_bar()
        
    def create_control_panel(self):
        """创建左侧控制面板"""
        control_frame = ttk.LabelFrame(self.main_frame, text="控制中心", padding="10")
        control_frame.grid(row=0, column=0, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # 图片上传按钮
        ttk.Button(control_frame, text="上传单张图片", command=self.upload_single_image).grid(row=0, column=0, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(control_frame, text="批量上传图片", command=self.upload_batch_images).grid(row=1, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # 分隔线
        ttk.Separator(control_frame, orient='horizontal').grid(row=2, column=0, sticky=(tk.W, tk.E), pady=10)
        
        # 处理按钮
        ttk.Button(control_frame, text="卡通风格转换", command=self.cartoonize_image).grid(row=3, column=0, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(control_frame, text="生成3D模型", command=self.generate_3d_model).grid(row=4, column=0, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(control_frame, text="实时预览", command=self.open_preview_window).grid(row=5, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # 分隔线
        ttk.Separator(control_frame, orient='horizontal').grid(row=6, column=0, sticky=(tk.W, tk.E), pady=10)
        
        # 导出按钮
        ttk.Button(control_frame, text="导出OBJ模型", command=lambda: self.export_model('obj')).grid(row=7, column=0, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(control_frame, text="导出STL模型", command=lambda: self.export_model('stl')).grid(row=8, column=0, sticky=(tk.W, tk.E), pady=5)
        ttk.Button(control_frame, text="批量导出", command=self.batch_export).grid(row=9, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # 分隔线
        ttk.Separator(control_frame, orient='horizontal').grid(row=10, column=0, sticky=(tk.W, tk.E), pady=10)
        
        # 进度条
        self.progress_var = tk.DoubleVar()
        ttk.Progressbar(control_frame, variable=self.progress_var, maximum=100).grid(row=11, column=0, sticky=(tk.W, tk.E), pady=5)
        
        # 配置列权重
        control_frame.columnconfigure(0, weight=1)
        
    def create_preview_area(self):
        """创建中间预览区域"""
        preview_frame = ttk.LabelFrame(self.main_frame, text="预览区域", padding="10")
        preview_frame.grid(row=0, column=1, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # 创建两个预览区域：原图和卡通图
        self.original_preview = ttk.LabelFrame(preview_frame, text="原图", padding="5")
        self.original_preview.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        self.cartoon_preview = ttk.LabelFrame(preview_frame, text="卡通图", padding="5")
        self.cartoon_preview.grid(row=0, column=1, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # 预览标签
        self.original_label = ttk.Label(self.original_preview, text="请上传图片")
        self.original_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.cartoon_label = ttk.Label(self.cartoon_preview, text="等待卡通化")
        self.cartoon_label.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # 配置网格权重
        preview_frame.columnconfigure(0, weight=1)
        preview_frame.columnconfigure(1, weight=1)
        preview_frame.rowconfigure(0, weight=1)
        self.original_preview.columnconfigure(0, weight=1)
        self.original_preview.rowconfigure(0, weight=1)
        self.cartoon_preview.columnconfigure(0, weight=1)
        self.cartoon_preview.rowconfigure(0, weight=1)
        
    def create_parameter_panel(self):
        """创建右侧参数调节面板"""
        param_frame = ttk.LabelFrame(self.main_frame, text="参数调节", padding="10")
        param_frame.grid(row=0, column=2, rowspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        
        # 3D模型参数
        ttk.Label(param_frame, text="3D模型参数", font=('Arial', 10, 'bold')).grid(row=0, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # 平滑度
        ttk.Label(param_frame, text="平滑度:").grid(row=1, column=0, sticky=tk.W, pady=2)
        self.smoothness_var = tk.DoubleVar(value=self.config.get('model.smoothness', 0.5))
        ttk.Scale(param_frame, from_=0.0, to=1.0, variable=self.smoothness_var, orient=tk.HORIZONTAL).grid(row=1, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 尺寸
        ttk.Label(param_frame, text="尺寸比例:").grid(row=2, column=0, sticky=tk.W, pady=2)
        self.size_var = tk.DoubleVar(value=self.config.get('model.size', 1.0))
        ttk.Scale(param_frame, from_=0.5, to=2.0, variable=self.size_var, orient=tk.HORIZONTAL).grid(row=2, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 厚度（新增）
        ttk.Label(param_frame, text="模型厚度:").grid(row=3, column=0, sticky=tk.W, pady=2)
        self.thickness_var = tk.DoubleVar(value=self.config.get('model.thickness', 0.12))
        ttk.Scale(param_frame, from_=0.02, to=0.3, variable=self.thickness_var, orient=tk.HORIZONTAL).grid(row=3, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 圆角边缘（新增）
        ttk.Label(param_frame, text="圆角边缘:").grid(row=4, column=0, sticky=tk.W, pady=2)
        self.edge_rounded_var = tk.BooleanVar(value=self.config.get('model.edge_rounded', True))
        ttk.Checkbutton(param_frame, text="启用圆角", variable=self.edge_rounded_var).grid(row=4, column=1, sticky=tk.W, pady=2)
        
        # 分隔线
        ttk.Separator(param_frame, orient='horizontal').grid(row=5, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 配色参数
        ttk.Label(param_frame, text="配色参数", font=('Arial', 10, 'bold')).grid(row=6, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # 颜色风格
        ttk.Label(param_frame, text="颜色风格:").grid(row=7, column=0, sticky=tk.W, pady=2)
        self.color_style_var = tk.StringVar(value=self.config.get('cartoon.color_style', 'vibrant'))
        color_combo = ttk.Combobox(param_frame, textvariable=self.color_style_var, values=['vibrant', 'pastel', 'warm', 'cool', 'monochrome'], state='readonly')
        color_combo.grid(row=7, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 饱和度
        ttk.Label(param_frame, text="饱和度:").grid(row=8, column=0, sticky=tk.W, pady=2)
        self.saturation_var = tk.DoubleVar(value=self.config.get('cartoon.saturation', 1.0))
        ttk.Scale(param_frame, from_=0.0, to=2.0, variable=self.saturation_var, orient=tk.HORIZONTAL).grid(row=8, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 分隔线
        ttk.Separator(param_frame, orient='horizontal').grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 底座参数
        ttk.Label(param_frame, text="底座样式", font=('Arial', 10, 'bold')).grid(row=10, column=0, columnspan=2, sticky=tk.W, pady=5)
        
        # 底座类型
        ttk.Label(param_frame, text="底座类型:").grid(row=11, column=0, sticky=tk.W, pady=2)
        self.base_style_var = tk.StringVar(value=self.config.get('model.base_style', 'circle'))
        base_combo = ttk.Combobox(param_frame, textvariable=self.base_style_var, values=['circle', 'square', 'rectangle', 'heart', 'star'], state='readonly')
        base_combo.grid(row=11, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 底座高度
        ttk.Label(param_frame, text="底座高度:").grid(row=12, column=0, sticky=tk.W, pady=2)
        self.base_height_var = tk.DoubleVar(value=self.config.get('model.base_height', 0.2))
        ttk.Scale(param_frame, from_=0.0, to=1.0, variable=self.base_height_var, orient=tk.HORIZONTAL).grid(row=12, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # 分隔线
        ttk.Separator(param_frame, orient='horizontal').grid(row=13, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        
        # 应用参数按钮
        ttk.Button(param_frame, text="应用参数", command=self.apply_parameters).grid(row=14, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        ttk.Button(param_frame, text="重置默认", command=self.reset_parameters).grid(row=15, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=5)
        
        # 配置列权重
        param_frame.columnconfigure(1, weight=1)
        
    def create_status_bar(self):
        """创建状态栏"""
        self.status_var = tk.StringVar(value="就绪")
        status_bar = ttk.Label(self.root, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
    def upload_single_image(self):
        """上传单张图片"""
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif"), ("所有文件", "*.*")]
        )
        
        if file_path:
            try:
                self.current_image = self.image_processor.load_image(file_path)
                self.display_original_image(file_path)
                self.status_var.set(f"已加载图片: {os.path.basename(file_path)}")
                self.logger.info(f"加载图片: {file_path}")
            except Exception as e:
                messagebox.showerror("错误", f"无法加载图片: {str(e)}")
                self.logger.error(f"加载图片失败: {str(e)}")
                
    def upload_batch_images(self):
        """批量上传图片"""
        file_paths = filedialog.askopenfilenames(
            title="选择多张图片文件",
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.bmp *.gif"), ("所有文件", "*.*")]
        )
        
        if file_paths:
            self.batch_images = list(file_paths)
            self.status_var.set(f"已选择 {len(self.batch_images)} 张图片进行批量处理")
            self.logger.info(f"批量加载 {len(self.batch_images)} 张图片")
            messagebox.showinfo("批量处理", f"已选择 {len(self.batch_images)} 张图片，将进行批量处理")
            
    def display_original_image(self, file_path):
        """显示原始图片"""
        try:
            img = Image.open(file_path)
            img.thumbnail((400, 400))
            photo = ImageTk.PhotoImage(img)
            
            self.original_label.config(image=photo, text="")
            self.original_label.image = photo
        except Exception as e:
            self.logger.error(f"显示图片失败: {str(e)}")
            
    def display_cartoon_image(self, cartoon_image):
        """显示卡通化图片"""
        try:
            # 转换为PIL图像
            if isinstance(cartoon_image, np.ndarray):
                img = Image.fromarray(cartoon_image)
            else:
                img = cartoon_image
                
            img.thumbnail((400, 400))
            photo = ImageTk.PhotoImage(img)
            
            self.cartoon_label.config(image=photo, text="")
            self.cartoon_label.image = photo
        except Exception as e:
            self.logger.error(f"显示卡通图片失败: {str(e)}")
            
    def cartoonize_image(self):
        """卡通化图片"""
        if self.current_image is None:
            messagebox.showwarning("警告", "请先上传图片")
            return
            
        try:
            self.status_var.set("正在进行卡通风格转换...")
            self.progress_var.set(30)
            
            # 获取参数
            color_style = self.color_style_var.get()
            saturation = self.saturation_var.get()
            
            # 卡通化处理
            self.current_cartoon = self.cartoonizer.cartoonize(
                self.current_image,
                color_style=color_style,
                saturation=saturation
            )
            
            self.progress_var.set(100)
            self.display_cartoon_image(self.current_cartoon)
            self.status_var.set("卡通风格转换完成")
            self.logger.info("卡通风格转换完成")
            
        except Exception as e:
            messagebox.showerror("错误", f"卡通化失败: {str(e)}")
            self.logger.error(f"卡通化失败: {str(e)}")
            self.status_var.set("卡通风格转换失败")
        finally:
            self.progress_var.set(0)
            
    def generate_3d_model(self):
        """生成3D模型"""
        if self.current_cartoon is None:
            messagebox.showwarning("警告", "请先进行卡通风格转换")
            return
            
        try:
            self.status_var.set("正在生成3D模型...")
            self.progress_var.set(30)
            
            # 获取参数
            smoothness = self.smoothness_var.get()
            size = self.size_var.get()
            thickness = self.thickness_var.get()
            edge_rounded = self.edge_rounded_var.get()
            base_style = self.base_style_var.get()
            base_height = self.base_height_var.get()
            
            # 生成3D模型
            self.current_model = self.model_generator.generate(
                self.current_cartoon,
                smoothness=smoothness,
                size=size,
                thickness=thickness,
                edge_rounded=edge_rounded,
                base_style=base_style,
                base_height=base_height
            )
            
            self.progress_var.set(100)
            self.status_var.set("3D模型生成完成")
            self.logger.info("3D模型生成完成")
            messagebox.showinfo("成功", "3D模型生成完成，可点击实时预览查看")
            
        except Exception as e:
            messagebox.showerror("错误", f"3D模型生成失败: {str(e)}")
            self.logger.error(f"3D模型生成失败: {str(e)}")
            self.status_var.set("3D模型生成失败")
        finally:
            self.progress_var.set(0)
            
    def open_preview_window(self):
        """打开实时预览窗口"""
        if self.current_model is None:
            messagebox.showwarning("警告", "请先生成3D模型")
            return
            
        try:
            self.status_var.set("正在打开实时预览窗口...")
            
            # 关闭之前的预览窗口
            if self.preview_window and self.preview_window.is_open():
                self.preview_window.close()
                
            # 创建新的预览窗口
            self.preview_window = PreviewWindow()
            self.preview_window.show(self.current_model)
            
            self.status_var.set("实时预览窗口已打开")
            self.logger.info("实时预览窗口已打开")
            
        except Exception as e:
            messagebox.showerror("错误", f"打开预览窗口失败: {str(e)}")
            self.logger.error(f"打开预览窗口失败: {str(e)}")
            self.status_var.set("打开预览窗口失败")
            
    def export_model(self, format_type):
        """导出模型"""
        if self.current_model is None:
            messagebox.showwarning("警告", "请先生成3D模型")
            return
            
        try:
            file_path = filedialog.asksaveasfilename(
                title=f"导出{format_type.upper()}模型",
                defaultextension=f".{format_type}",
                filetypes=[(f"{format_type.upper()}文件", f"*.{format_type}"), ("所有文件", "*.*")]
            )
            
            if file_path:
                self.status_var.set(f"正在导出{format_type.upper()}模型...")
                self.progress_var.set(50)
                
                self.model_generator.export(self.current_model, file_path, format_type)
                
                self.progress_var.set(100)
                self.status_var.set(f"{format_type.upper()}模型导出完成: {os.path.basename(file_path)}")
                self.logger.info(f"导出{format_type.upper()}模型: {file_path}")
                messagebox.showinfo("成功", f"模型已导出到: {file_path}")
                
        except Exception as e:
            messagebox.showerror("错误", f"导出模型失败: {str(e)}")
            self.logger.error(f"导出模型失败: {str(e)}")
            self.status_var.set("导出模型失败")
        finally:
            self.progress_var.set(0)
            
    def batch_export(self):
        """批量导出"""
        if not self.batch_images:
            messagebox.showwarning("警告", "请先批量上传图片")
            return
            
        try:
            output_dir = filedialog.askdirectory(title="选择输出目录")
            
            if not output_dir:
                return
                
            self.status_var.set("正在进行批量处理...")
            self.progress_var.set(0)
            
            # 在后台线程中处理
            def process_batch():
                total = len(self.batch_images)
                for i, image_path in enumerate(self.batch_images):
                    try:
                        # 更新进度
                        progress = (i + 1) / total * 100
                        self.progress_var.set(progress)
                        self.status_var.set(f"正在处理第 {i+1}/{total} 张图片...")
                        
                        # 加载图片
                        img = self.image_processor.load_image(image_path)
                        
                        # 卡通化
                        color_style = self.color_style_var.get()
                        saturation = self.saturation_var.get()
                        cartoon = self.cartoonizer.cartoonize(
                            img,
                            color_style=color_style,
                            saturation=saturation
                        )
                        
                        # 生成3D模型
                        smoothness = self.smoothness_var.get()
                        size = self.size_var.get()
                        thickness = self.thickness_var.get()
                        edge_rounded = self.edge_rounded_var.get()
                        base_style = self.base_style_var.get()
                        base_height = self.base_height_var.get()
                        model = self.model_generator.generate(
                            cartoon,
                            smoothness=smoothness,
                            size=size,
                            thickness=thickness,
                            edge_rounded=edge_rounded,
                            base_style=base_style,
                            base_height=base_height
                        )
                        
                        # 导出模型
                        base_name = os.path.splitext(os.path.basename(image_path))[0]
                        obj_path = os.path.join(output_dir, f"{base_name}.obj")
                        stl_path = os.path.join(output_dir, f"{base_name}.stl")
                        
                        self.model_generator.export(model, obj_path, 'obj')
                        self.model_generator.export(model, stl_path, 'stl')
                        
                        self.logger.info(f"批量处理完成: {image_path}")
                        
                    except Exception as e:
                        self.logger.error(f"批量处理失败 {image_path}: {str(e)}")
                        
                # 完成
                self.progress_var.set(100)
                self.status_var.set("批量处理完成")
                messagebox.showinfo("成功", f"批量处理完成！共处理 {total} 张图片，结果保存在: {output_dir}")
                
            # 启动后台线程
            thread = threading.Thread(target=process_batch)
            thread.daemon = True
            thread.start()
            
        except Exception as e:
            messagebox.showerror("错误", f"批量处理失败: {str(e)}")
            self.logger.error(f"批量处理失败: {str(e)}")
            self.status_var.set("批量处理失败")
            
    def apply_parameters(self):
        """应用当前参数"""
        try:
            # 更新配置
            self.config.set('model.smoothness', self.smoothness_var.get())
            self.config.set('model.size', self.size_var.get())
            self.config.set('model.thickness', self.thickness_var.get())
            self.config.set('model.edge_rounded', self.edge_rounded_var.get())
            self.config.set('cartoon.color_style', self.color_style_var.get())
            self.config.set('cartoon.saturation', self.saturation_var.get())
            self.config.set('model.base_style', self.base_style_var.get())
            self.config.set('model.base_height', self.base_height_var.get())
            
            # 保存配置
            self.config.save()
            
            self.status_var.set("参数已应用")
            self.logger.info("参数已应用并保存")
            
            # 如果已有模型，提示重新生成
            if self.current_model is not None:
                if messagebox.askyesno("重新生成", "参数已更改，是否重新生成3D模型？"):
                    self.generate_3d_model()
                    
        except Exception as e:
            messagebox.showerror("错误", f"应用参数失败: {str(e)}")
            self.logger.error(f"应用参数失败: {str(e)}")
            
    def reset_parameters(self):
        """重置为默认参数"""
        try:
            self.smoothness_var.set(0.5)
            self.size_var.set(1.0)
            self.thickness_var.set(0.12)
            self.edge_rounded_var.set(True)
            self.color_style_var.set('vibrant')
            self.saturation_var.set(1.0)
            self.base_style_var.set('circle')
            self.base_height_var.set(0.2)
            
            self.status_var.set("参数已重置为默认值")
            self.logger.info("参数已重置为默认值")
            
        except Exception as e:
            messagebox.showerror("错误", f"重置参数失败: {str(e)}")
            self.logger.error(f"重置参数失败: {str(e)}")
            
    def run(self):
        """运行应用"""
        self.logger.info("3D卡通摆件小工具启动")
        self.status_var.set("3D卡通摆件小工具就绪")
        self.root.mainloop()
        self.logger.info("3D卡通摆件小工具退出")


def main():
    """主函数"""
    app = Cartoon3DApp()
    app.run()


if __name__ == "__main__":
    main()
