"""
PDF处理器 - 支持文本型和扫描版PDF
"""
import fitz  # PyMuPDF
import easyocr
import numpy as np
from PIL import Image
import io
from typing import List

class PDFProcessor:
    def __init__(self, use_ocr=True):
        self.use_ocr = use_ocr
        self.ocr_reader = None
        if use_ocr:
            try:
                # 初始化EasyOCR，支持英文和中文
                # 'ch_sim' 是简体中文的正确代码
                print("正在初始化OCR引擎（首次运行需要下载模型，请稍候）...")
                self.ocr_reader = easyocr.Reader(['en', 'ch_sim'], gpu=False)
                print("OCR引擎初始化完成")
            except Exception as e:
                print(f"OCR初始化失败: {e}")
                print("将仅支持文本型PDF")
                self.use_ocr = False
                self.ocr_reader = None
    
    def is_text_pdf(self, pdf_path: str) -> bool:
        """判断是否为文本型PDF"""
        doc = fitz.open(pdf_path)
        for page_num in range(min(3, len(doc))):  # 检查前3页
            page = doc[page_num]
            text = page.get_text()
            if len(text.strip()) > 50:  # 如果有较多文本内容
                doc.close()
                return True
        doc.close()
        return False
    
    def extract_text_from_pdf(self, pdf_path: str) -> List[dict]:
        """
        从PDF提取文本，返回结构化数据
        返回格式: [{"page": 1, "text": "...", "type": "text/ocr"}, ...]
        """
        doc = fitz.open(pdf_path)
        pages_content = []
        
        # 先判断PDF类型
        is_text = self.is_text_pdf(pdf_path)
        pdf_type = "文本型" if is_text else "扫描版"
        print(f"检测到 {pdf_type} PDF")
        
        for page_num in range(len(doc)):
            page = doc[page_num]
            
            if is_text:
                # 文本型PDF直接提取
                text = page.get_text()
                pages_content.append({
                    "page": page_num + 1,
                    "text": text,
                    "type": "text"
                })
                print(f"  第 {page_num + 1} 页：文本提取完成")
            else:
                # 扫描版PDF使用OCR
                if self.use_ocr and self.ocr_reader:
                    try:
                        print(f"  第 {page_num + 1} 页：正在进行OCR识别...")
                        # 将页面转换为图片，放大2倍提高OCR精度
                        mat = fitz.Matrix(2, 2)
                        pix = page.get_pixmap(matrix=mat)
                        img_data = pix.tobytes("png")
                        
                        # 转换为numpy数组
                        img = Image.open(io.BytesIO(img_data))
                        img_array = np.array(img)
                        
                        # OCR识别
                        results = self.ocr_reader.readtext(img_array)
                        
                        # 合并OCR结果
                        text = "\n".join([result[1] for result in results])
                        
                        pages_content.append({
                            "page": page_num + 1,
                            "text": text,
                            "type": "ocr"
                        })
                        print(f"  第 {page_num + 1} 页：OCR识别完成")
                    except Exception as e:
                        print(f"  第 {page_num + 1} 页：OCR失败 - {e}")
                        pages_content.append({
                            "page": page_num + 1,
                            "text": "",
                            "type": "error"
                        })
                else:
                    pages_content.append({
                        "page": page_num + 1,
                        "text": "",
                        "type": "skipped"
                    })
        
        doc.close()
        return pages_content


if __name__ == "__main__":
    # 测试
    import sys
    if len(sys.argv) > 1:
        pdf_path = sys.argv[1]
    else:
        pdf_path = "Democracy at work  a cure for capitalism (Richard D. Wolff) (Z-Library) (1)-3-18.pdf"
    
    print(f"测试PDF: {pdf_path}")
    processor = PDFProcessor(use_ocr=True)
    content = processor.extract_text_from_pdf(pdf_path)
    print(f"\n提取了 {len(content)} 页")
    for page in content[:2]:
        print(f"\n--- 第 {page['page']} 页 ({page['type']}) ---")
        print(page['text'][:200] + "...")
