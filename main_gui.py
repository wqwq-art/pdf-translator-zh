"""
PDF翻译器 - 主程序（图形界面版本）
使用Tkinter构建简单易用的GUI
"""
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import threading
import os
from pathlib import Path

class PDFTranslatorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("PDF智能翻译器")
        self.root.geometry("700x600")
        
        # 变量
        self.pdf_path = tk.StringVar()
        self.api_key = tk.StringVar()
        self.output_path = tk.StringVar()
        self.include_original = tk.BooleanVar(value=False)
        self.use_ocr = tk.BooleanVar(value=True)
        
        # 尝试从配置文件加载API密钥
        try:
            from config import QWEN_API_KEY
            if QWEN_API_KEY != "your-api-key-here":
                self.api_key.set(QWEN_API_KEY)
        except:
            pass
        
        self.create_widgets()
    
    def create_widgets(self):
        """创建界面组件"""
        # 标题
        title_label = tk.Label(self.root, text="PDF智能翻译器", 
                              font=("Arial", 18, "bold"))
        title_label.pack(pady=10)
        
        # API密钥输入
        api_frame = tk.LabelFrame(self.root, text="千问API密钥", padx=10, pady=5)
        api_frame.pack(fill=tk.X, padx=10, pady=5)
        
        api_entry = tk.Entry(api_frame, textvariable=self.api_key, 
                           width=60, show="*")
        api_entry.pack(side=tk.LEFT, padx=5)
        
        # PDF文件选择
        file_frame = tk.LabelFrame(self.root, text="PDF文件", padx=10, pady=5)
        file_frame.pack(fill=tk.X, padx=10, pady=5)
        
        file_entry = tk.Entry(file_frame, textvariable=self.pdf_path, 
                            width=50)
        file_entry.pack(side=tk.LEFT, padx=5)
        
        browse_btn = tk.Button(file_frame, text="浏览...", 
                              command=self.browse_pdf)
        browse_btn.pack(side=tk.LEFT, padx=5)
        
        # 输出路径选择
        output_frame = tk.LabelFrame(self.root, text="输出文件", padx=10, pady=5)
        output_frame.pack(fill=tk.X, padx=10, pady=5)
        
        output_entry = tk.Entry(output_frame, textvariable=self.output_path, 
                               width=50)
        output_entry.pack(side=tk.LEFT, padx=5)
        
        output_btn = tk.Button(output_frame, text="选择路径...", 
                              command=self.browse_output)
        output_btn.pack(side=tk.LEFT, padx=5)
        
        # 选项
        options_frame = tk.LabelFrame(self.root, text="选项", padx=10, pady=5)
        options_frame.pack(fill=tk.X, padx=10, pady=5)
        
        ocr_check = tk.Checkbutton(options_frame, text="启用OCR（支持扫描版PDF）", 
                                  variable=self.use_ocr)
        ocr_check.pack(side=tk.LEFT, padx=5)
        
        original_check = tk.Checkbutton(options_frame, 
                                       text="包含原文对照", 
                                       variable=self.include_original)
        original_check.pack(side=tk.LEFT, padx=5)
        
        # 进度显示
        progress_frame = tk.LabelFrame(self.root, text="处理进度", padx=10, pady=5)
        progress_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.progress_text = scrolledtext.ScrolledText(progress_frame, 
                                                       height=15, width=70)
        self.progress_text.pack(fill=tk.BOTH, expand=True)
        
        # 按钮
        button_frame = tk.Frame(self.root)
        button_frame.pack(fill=tk.X, padx=10, pady=10)
        
        self.start_btn = tk.Button(button_frame, text="开始翻译", 
                             command=self.start_translation,
                             bg="#4CAF50", fg="white",
                             font=("Arial", 12, "bold"),
                             width=15)
        self.start_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(button_frame, text="退出", 
                              command=self.root.quit,
                              font=("Arial", 12),
                              width=15)
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        # 状态栏
        self.status_label = tk.Label(self.root, text="就绪", bd=1, 
                                    relief=tk.SUNKEN, anchor=tk.W)
        self.status_label.pack(side=tk.BOTTOM, fill=tk.X)
    
    def browse_pdf(self):
        """选择PDF文件"""
        filename = filedialog.askopenfilename(
            title="选择PDF文件",
            filetypes=[("PDF文件", "*.pdf"), ("所有文件", "*.*")]
        )
        if filename:
            self.pdf_path.set(filename)
            # 自动设置输出路径
            if not self.output_path.get():
                pdf_name = Path(filename).stem
                output_dir = Path(filename).parent
                self.output_path.set(str(output_dir / f"{pdf_name}_翻译版.docx"))
    
    def browse_output(self):
        """选择输出路径"""
        filename = filedialog.asksaveasfilename(
            title="保存为",
            defaultextension=".docx",
            filetypes=[("Word文档", "*.docx"), ("所有文件", "*.*")]
        )
        if filename:
            self.output_path.set(filename)
    
    def log_progress(self, message):
        """记录进度信息"""
        self.progress_text.insert(tk.END, message + "\n")
        self.progress_text.see(tk.END)
        self.progress_text.update()
    
    def start_translation(self):
        """开始翻译"""
        # 验证输入
        if not self.api_key.get():
            messagebox.showerror("错误", "请输入千问API密钥")
            return
        
        if not self.pdf_path.get():
            messagebox.showerror("错误", "请选择PDF文件")
            return
        
        if not self.output_path.get():
            messagebox.showerror("错误", "请选择输出文件路径")
            return
        
        if not os.path.exists(self.pdf_path.get()):
            messagebox.showerror("错误", "PDF文件不存在")
            return
        
        # 在新线程中执行翻译
        thread = threading.Thread(target=self.translate_thread)
        thread.daemon = True
        thread.start()
    
    def translate_thread(self):
        """翻译线程"""
        try:
            self.root.after(0, lambda: self.status_label.config(text="正在处理..."))
            self.root.after(0, lambda: self.start_btn.config(state=tk.DISABLED))
            
            # 清空进度显示
            self.root.after(0, lambda: self.progress_text.delete(1.0, tk.END))
            
            # 导入模块
            from pdf_processor import PDFProcessor
            from translator import Translator
            from docx_generator import DocxGenerator
            
            # 1. 提取PDF内容
            self.root.after(0, lambda: self.log_progress("正在分析PDF..."))
            processor = PDFProcessor(use_ocr=self.use_ocr.get())
            pages_content = processor.extract_text_from_pdf(self.pdf_path.get())
            
            self.root.after(0, lambda: self.log_progress(
                f"✓ PDF提取完成，共 {len(pages_content)} 页"
            ))
            
            # 2. 翻译
            self.root.after(0, lambda: self.log_progress("\n开始翻译..."))
            translator = Translator(self.api_key.get())
            
            def progress_callback(current, total, message):
                self.root.after(0, lambda: self.log_progress(
                    f"[{current}/{total}] {message}"
                ))
            
            translated_pages = translator.translate_document(
                pages_content, 
                progress_callback
            )
            
            # 3. 生成DOCX
            self.root.after(0, lambda: self.log_progress("\n正在生成Word文档..."))
            generator = DocxGenerator()
            
            # 添加文档标题
            pdf_name = Path(self.pdf_path.get()).stem
            generator.add_title(f"{pdf_name} - 翻译版")
            
            # 添加翻译内容
            generator.add_translation(translated_pages, 
                                     self.include_original.get())
            
            # 保存
            generator.save(self.output_path.get())
            
            self.root.after(0, lambda: self.log_progress(
                f"\n✓ 翻译完成！文件已保存到:\n{self.output_path.get()}"
            ))
            
            self.root.after(0, lambda: self.status_label.config(text="完成"))
            self.root.after(0, lambda: messagebox.showinfo("成功", "翻译完成！"))
            
        except Exception as e:
            error_msg = f"翻译失败: {str(e)}"
            self.root.after(0, lambda: self.log_progress(f"\n✗ {error_msg}"))
            self.root.after(0, lambda: self.status_label.config(text="失败"))
            self.root.after(0, lambda: messagebox.showerror("错误", error_msg))
        
        finally:
            self.root.after(0, lambda: self.start_btn.config(state=tk.NORMAL))
    
    def cancel_translation(self):
        """取消翻译"""
        if messagebox.askyesno("确认", "确定要取消翻译吗？"):
            self.root.quit()


def main():
    root = tk.Tk()
    app = PDFTranslatorApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
