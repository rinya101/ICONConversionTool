import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import os
import sys
from PIL import Image, ImageTk

""" 全局配置 """
IMG_PATH = "img.png"
ICO_PATH = "icon.ico"

BackGround = "#FFFFFF"
ImgFrameBG = "#FFFFFF"
imgPreviousBG = "#EAFFFF"
imgConvertedBG = "#D4FFF6"
ButtonBG = "#DCFFF1"
ButtonFontColor = "#264D89"
ButtonFont = ('宋体', 11, 'bold')
LOGO_PATH = "misc/logo.ico"
ROOTHEIGHT = 400
ROOTWIDTH = 600

IMGFRAME_WIDTH = ROOTWIDTH - 10
IMGFRAME_HEIGHT = ROOTHEIGHT - 20
IMG_PREVIOUS_WIDTH = IMGFRAME_WIDTH / 2 - 10
IMG_CONVERTED_WIDTH = IMGFRAME_WIDTH / 2 - 10


class ConversionTool:
    
    def __init__(self):
        self.Window = tk.Tk()
        self.Window.title("ICON转换工具")
        self.Window.geometry(f"{ROOTWIDTH}x{ROOTHEIGHT}")
        self.Window.iconbitmap(LOGO_PATH)
        self.Window.resizable(False, False)
        self.Window.config(bg=BackGround)
        
        self.original_img_obj = None
        self.converted_img_obj = None
        self.current_input_path = ""
        self.ico_sizes = [(16,16), (32,32), (48,48), (64,64), (128,128), (256,256)]
        self.is_converted = False  # 标记是否已完成转换
        
        # 定义export文件夹路径：当前程序运行目录下的export
        self.export_dir = os.path.join(os.getcwd(), "export")
        # 确保export文件夹存在（不存在则创建）
        if not os.path.exists(self.export_dir):
            os.makedirs(self.export_dir)
        
        self._create_menu()
        self._create_ui()
        
    def get_app_path(self):
        """获取程序实际运行路径（适配开发/打包后环境）"""
        if hasattr(sys, '_MEIPASS'):
            # 打包成EXE后，返回EXE所在路径
            return os.path.dirname(sys.executable)
        else:
            # 开发环境，返回py文件所在路径
            return os.path.dirname(os.path.abspath(__file__))

    def _create_menu(self):
        menubar = tk.Menu(self.Window)
        
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="打开图片", command=self._select_image, accelerator="Ctrl+O")
        file_menu.add_command(label="转换为ICO", command=self._convert_to_ico, accelerator="Ctrl+T")
        file_menu.add_command(label="保存ICO", command=self._save_ico, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="退出", command=self._exit_app, accelerator="Alt+F4")
        menubar.add_cascade(label="文件", menu=file_menu)
        
        setting_menu = tk.Menu(menubar, tearoff=0)
        setting_menu.add_command(label="自定义ICO尺寸", command=self._set_ico_sizes)
        setting_menu.add_command(label="清空预览", command=self._clear_preview)
        menubar.add_cascade(label="设置", menu=setting_menu)
        
        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="使用说明", command=self._show_help)
        help_menu.add_command(label="关于", command=self._show_about)
        menubar.add_cascade(label="帮助", menu=help_menu)
        
        self.Window.config(menu=menubar)
        self.Window.bind("<Control-o>", lambda e: self._select_image())
        self.Window.bind("<Control-t>", lambda e: self._convert_to_ico())
        self.Window.bind("<Control-s>", lambda e: self._save_ico())
        
    def _create_ui(self):
        # 图片显示主框架
        self.imgFrame = tk.Frame(
            self.Window, bg=ImgFrameBG,
            width=IMGFRAME_WIDTH, height=IMGFRAME_HEIGHT
        )
        self.imgFrame.pack(padx=5, pady=5)
        self.imgFrame.pack_propagate(False)
        
        # ========== 左侧预览框 ==========
        self.imgPreviousFrame = tk.Frame(
            self.imgFrame, bg=imgPreviousBG,
            width=IMG_PREVIOUS_WIDTH, height=IMGFRAME_HEIGHT
        )
        self.imgPreviousFrame.pack(padx=5, pady=5, side=tk.LEFT)
        self.imgPreviousFrame.pack_propagate(False)
        # 绑定Ctrl+左键选图
        self.imgPreviousFrame.bind("<Control-Button-1>", lambda e: self._select_image())
        
        # 左侧图片预览标签
        self.img_preview_label = tk.Label(self.imgPreviousFrame, bg=imgPreviousBG)
        self.img_preview_label.pack(expand=True, fill=tk.BOTH, padx=2, pady=2)
        
        # ========== 左侧底部按钮框架（选择+转换） ==========
        left_btn_frame = tk.Frame(self.imgPreviousFrame, bg=imgPreviousBG)
        left_btn_frame.pack(side=tk.BOTTOM, pady=5, fill=tk.X, padx=5)
        
        # 选择图片按钮
        tk.Button(
            left_btn_frame, text="选择图片", command=self._select_image,
            bg=ButtonBG, fg=ButtonFontColor, relief=tk.RAISED, width=14, font=ButtonFont
        ).pack(side=tk.LEFT, padx=2)
        
        # 转换为ICO按钮
        tk.Button(
            left_btn_frame, text="转换为ICO", command=self._convert_to_ico,
            bg=ButtonBG, fg=ButtonFontColor, relief=tk.RAISED, width=14, font=ButtonFont
        ).pack(side=tk.RIGHT, padx=2)
        
        # 初始显示默认图片（若存在）
        if os.path.exists(IMG_PATH):
            self._load_image_to_preview(IMG_PATH)
        
        # ========== 右侧预览框 ==========
        self.imgConvertedFrame = tk.Frame(
            self.imgFrame, bg=imgConvertedBG,
            width=IMG_CONVERTED_WIDTH, height=IMGFRAME_HEIGHT
        )
        self.imgConvertedFrame.pack(padx=5, pady=5, side=tk.RIGHT)
        self.imgConvertedFrame.pack_propagate(False)
        # 单击转换 + 双击保存
        self.imgConvertedFrame.bind("<Button-1>", lambda e: self._convert_to_ico())
        self.imgConvertedFrame.bind("<Double-Button-1>", lambda e: self._save_ico())
        
        # 右侧图片预览标签
        self.img_converted_label = tk.Label(self.imgConvertedFrame, bg=imgConvertedBG)
        self.img_converted_label.pack(expand=True, fill=tk.BOTH, padx=2, pady=2)
        
        # ========== 右侧底部按钮框架（保存+清理） ==========
        right_btn_frame = tk.Frame(self.imgConvertedFrame, bg=imgConvertedBG)
        right_btn_frame.pack(side=tk.BOTTOM, pady=5, fill=tk.X, padx=5)
        
        # 保存ICO按钮
        tk.Button(
            right_btn_frame, text="保存ICO", command=self._save_ico,
            bg=ButtonBG, fg=ButtonFontColor, relief=tk.RAISED, width=14, font=ButtonFont
        ).pack(side=tk.LEFT, padx=2)
        
        # 清理预览按钮
        tk.Button(
            right_btn_frame, text="清理预览", command=self._clear_preview,
            bg=ButtonBG, fg=ButtonFontColor, relief=tk.RAISED, width=14, font=ButtonFont
        ).pack(side=tk.RIGHT, padx=2)
    
    # ========== 功能函数 ==========
    def _select_image(self):
        # 获取程序当前路径（开发时是py文件路径，打包后是EXE路径）
        current_path = self.get_app_path()
        
        file_path = filedialog.askopenfilename(
            title="选择图片文件",
            initialdir=current_path,  # 默认定位到程序当前路径
            filetypes=[("图片文件", "*.png *.jpg *.jpeg *.bmp *.gif"), ("所有文件", "*.*")]
        )
        if not file_path:
            return
        self.current_input_path = file_path
        self._load_image_to_preview(file_path)
        self.img_converted_label.config(image="")
        self.converted_img_obj = None
        self.is_converted = False

    def _load_image_to_preview(self, img_path):
        try:
            img = Image.open(img_path)
            target_width = int(IMG_PREVIOUS_WIDTH - 20)
            target_height = int(IMGFRAME_HEIGHT - 50)  # 预留按钮高度
            img.thumbnail((target_width, target_height))
            self.original_img_obj = ImageTk.PhotoImage(img)
            self.img_preview_label.config(image=self.original_img_obj)
        except Exception as e:
            messagebox.showerror("加载失败", f"图片加载出错：{str(e)}")
    
    def _convert_to_ico(self):
        if not self.current_input_path:
            messagebox.showwarning("未选择文件", "请先选择要转换的图片！")
            return
        try:
            with Image.open(self.current_input_path) as img:
                if img.mode != 'RGBA':
                    img = img.convert('RGBA')
                temp_ico_path = "temp_icon.ico"
                img.save(temp_ico_path, format='ICO', sizes=self.ico_sizes)
            ico_img = Image.open(temp_ico_path)
            target_width = int(IMG_CONVERTED_WIDTH - 20)
            target_height = int(IMGFRAME_HEIGHT - 50)  # 预留按钮高度
            ico_img.thumbnail((target_width, target_height))
            self.converted_img_obj = ImageTk.PhotoImage(ico_img)
            self.img_converted_label.config(image=self.converted_img_obj)
            self.is_converted = True
            # 转换成功不需要提示
            # messagebox.showinfo("转换成功", "图片已成功转换为ICO格式！\n双击右侧区域可直接保存")
        except Exception as e:
            messagebox.showerror("转换失败", f"ICO转换出错：{str(e)}")
    
    def _save_ico(self):
        if not self.is_converted or not os.path.exists("temp_icon.ico"):
            messagebox.showwarning("未转换", "请先完成ICO转换后再保存！")
            return
        
        # ========== 核心修改：设置默认保存路径为export文件夹 ==========
        # 提取原图片文件名（去掉后缀），作为默认文件名
        if self.current_input_path:
            # 获取原文件名（如 "test.png" → "test"）
            default_filename = os.path.splitext(os.path.basename(self.current_input_path))[0] + ".ico"
        else:
            default_filename = "icon.ico"
        
        # 打开保存对话框，初始目录设为export文件夹，初始文件名设为原图片名
        save_path = filedialog.asksaveasfilename(
            title="保存ICO文件",
            initialdir=self.export_dir,  # 默认定位到export文件夹
            initialfile=default_filename,  # 默认文件名
            defaultextension=".ico",
            filetypes=[("ICO图标", "*.ico"), ("所有文件", "*.*")]
        )
        if not save_path:
            return
        
        try:
            import shutil
            shutil.copy("temp_icon.ico", save_path)
            messagebox.showinfo("保存成功", f"ICO文件已保存到：\n{save_path}")
        except Exception as e:
            messagebox.showerror("保存失败", f"文件保存出错：{str(e)}")
    
    def _clear_preview(self):
        """清理/清空预览"""
        self.img_preview_label.config(image="")
        self.img_converted_label.config(image="")
        self.original_img_obj = None
        self.converted_img_obj = None
        self.current_input_path = ""
        self.is_converted = False
    
    def _exit_app(self):
        if os.path.exists("temp_icon.ico"):
            try:
                os.remove("temp_icon.ico")
            except:
                pass
        self.Window.quit()
        
    def _set_ico_sizes(self):
        current_sizes_str = ",".join([str(s[0]) for s in self.ico_sizes])
        input_str = simpledialog.askstring(
            "自定义ICO尺寸", 
            "请输入ICO尺寸（逗号分隔，如16,32,48）：",
            initialvalue=current_sizes_str
        )
        if not input_str:
            return
        try:
            sizes = [int(s.strip()) for s in input_str.split(',') if s.strip()]
            if not sizes:
                raise ValueError("尺寸不能为空")
            self.ico_sizes = [(s, s) for s in sorted(list(set(sizes)))]
            messagebox.showinfo("设置成功", f"ICO尺寸已设置为：{self.ico_sizes}")
        except ValueError:
            messagebox.showerror("输入错误", "请输入合法的数字（逗号分隔）！")
        
    def _show_help(self):
        help_text = """
        ICON转换工具使用说明：
        1. 按住Ctrl+左键点击左侧预览框/点击「选择图片」按钮选择图片
        2. 单击右侧预览框/点击「转换为ICO」按钮开始转换
        3. 转换完成后：
           - 双击右侧预览框/点击「保存ICO」按钮保存文件（默认保存到export文件夹）
           - 点击「清理预览」按钮清空所有预览内容
        
        快捷键：
        - 打开图片：Ctrl+O
        - 转换为ICO：Ctrl+T
        - 保存ICO：Ctrl+S
        """
        messagebox.showinfo("使用说明", help_text)
        
    def _show_about(self):
        about_text = """
        ICON转换工具 v1.0
        基于Python + Tkinter + Pillow开发
        功能：将普通图片转换为Windows ICO图标格式
        支持格式：PNG、JPG、JPEG、BMP、GIF
        """
        messagebox.showinfo("关于", about_text)


if __name__ == '__main__':
    Image.MAX_IMAGE_PIXELS = None
    Win = ConversionTool()
    Win.Window.mainloop()
    
    if os.path.exists("temp_icon.ico"):
        try:
            os.remove("temp_icon.ico")
        except:
            pass