"""
DOCX生成器 - 生成格式化的Word文档
"""
from docx import Document
from docx.shared import Pt, RGBColor, Inches
from docx.enum.text import WD_PARAGRAPH_ALIGNMENT
from docx.oxml.ns import qn
from typing import List, Dict

class DocxGenerator:
    def __init__(self):
        self.doc = Document()
        self.setup_styles()
    
    def setup_styles(self):
        """设置文档样式"""
        # 设置默认中文字体
        style = self.doc.styles['Normal']
        style.font.name = '宋体'
        style._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        style.font.size = Pt(12)
    
    def add_title(self, text: str):
        """添加标题"""
        para = self.doc.add_paragraph()
        run = para.add_run(text)
        run.font.name = '黑体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
        run.font.size = Pt(16)
        run.font.bold = True
        para.alignment = WD_PARAGRAPH_ALIGNMENT.CENTER
        self.doc.add_paragraph()  # 空行
    
    def add_heading(self, text: str, level: int = 1):
        """添加标题"""
        heading = self.doc.add_heading(text, level=level)
        # 设置中文字体
        for run in heading.runs:
            run.font.name = '黑体'
            run._element.rPr.rFonts.set(qn('w:eastAsia'), '黑体')
    
    def add_paragraph(self, text: str):
        """添加正文段落"""
        if not text or not text.strip():
            return
        
        para = self.doc.add_paragraph()
        run = para.add_run(text)
        run.font.name = '宋体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '宋体')
        run.font.size = Pt(12)
        return para
    
    def add_note(self, note_text: str, note_num: int):
        """添加注释"""
        para = self.doc.add_paragraph()
        run = para.add_run(f"[注{note_num}] {note_text}")
        run.font.name = '楷体'
        run._element.rPr.rFonts.set(qn('w:eastAsia'), '楷体')
        run.font.size = Pt(10)
        run.font.italic = True
        run.font.color.rgb = RGBColor(128, 128, 128)
        return para
    
    def process_and_add_translation(self, translated_text: str):
        """处理翻译文本，识别注释并格式化添加"""
        if not translated_text or not translated_text.strip():
            return
        
        lines = translated_text.split('\n')
        note_counter = 0
        current_para = []
        
        for line in lines:
            line = line.strip()
            if not line:
                # 空行表示段落结束
                if current_para:
                    para_text = ' '.join(current_para)
                    self.add_paragraph(para_text)
                    current_para = []
            elif line.startswith('[注') or line.startswith('（注') or (line.startswith('[') and '注' in line[:10]):
                # 这可能是注释行
                note_counter += 1
                # 提取注释内容
                note_content = line
                for marker in ['[注]', f'[注{note_counter}]', '（注）', f'（注{note_counter}）']:
                    note_content = note_content.replace(marker, '')
                note_content = note_content.strip()
                if note_content:
                    self.add_note(note_content, note_counter)
            else:
                current_para.append(line)
        
        # 添加最后一个段落
        if current_para:
            para_text = ' '.join(current_para)
            self.add_paragraph(para_text)
    
    def add_page_break(self):
        """添加分页符"""
        self.doc.add_page_break()
    
    def add_translation(self, translated_pages: List[Dict], 
                       include_original: bool = False):
        """添加完整的翻译内容"""
        for idx, page_data in enumerate(translated_pages):
            page_num = page_data["page"]
            translated = page_data.get("translated", "")
            
            # 添加页码标记
            self.add_heading(f"第 {page_num} 页", level=2)
            
            if include_original:
                # 添加原文
                self.add_heading("原文：", level=3)
                original = page_data.get("original", "")
                if original:
                    self.add_paragraph(original)
                self.doc.add_paragraph()
                
                # 添加译文标记
                self.add_heading("译文：", level=3)
            
            # 添加翻译内容
            if translated and translated.strip():
                self.process_and_add_translation(translated)
            
            # 分页（除了最后一页）
            if idx < len(translated_pages) - 1:
                self.add_page_break()
    
    def save(self, output_path: str):
        """保存文档"""
        try:
            self.doc.save(output_path)
            print(f"✓ 文档已保存到: {output_path}")
            return True
        except Exception as e:
            print(f"✗ 保存文档失败: {e}")
            return False


if __name__ == "__main__":
    # 测试
    generator = DocxGenerator()
    generator.add_title("测试文档")
    generator.add_paragraph("这是一段测试文本。")
    generator.add_note("这是一个测试注释。", 1)
    generator.save("test_output.docx")
    print("测试完成")
