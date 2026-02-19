"""
翻译器核心 - 使用千问API进行翻译和检查
"""
import dashscope
from dashscope import Generation
from typing import List, Dict
import time
import tiktoken

class Translator:
    def __init__(self, api_key: str, model="qwen-max"):
        dashscope.api_key = api_key
        self.model = model
        self.tokenizer = tiktoken.get_encoding("cl100k_base")
    
    def count_tokens(self, text: str) -> int:
        """估算token数量"""
        return len(self.tokenizer.encode(text))
    
    def split_text_by_tokens(self, text: str, max_tokens: int = 3500) -> List[str]:
        """
        按token数量分块，确保不超过限制
        """
        paragraphs = text.split("\n\n")
        chunks = []
        current_chunk = ""
        current_tokens = 0
        
        for para in paragraphs:
            para_tokens = self.count_tokens(para)
            
            # 如果单个段落就超过限制，需要进一步分割
            if para_tokens > max_tokens:
                if current_chunk:
                    chunks.append(current_chunk)
                    current_chunk = ""
                    current_tokens = 0
                
                # 按句子分割
                sentences = para.split(". ")
                for sentence in sentences:
                    sent_tokens = self.count_tokens(sentence)
                    if current_tokens + sent_tokens > max_tokens:
                        if current_chunk:
                            chunks.append(current_chunk)
                        current_chunk = sentence + ". "
                        current_tokens = sent_tokens
                    else:
                        current_chunk += sentence + ". "
                        current_tokens += sent_tokens
            else:
                if current_tokens + para_tokens > max_tokens:
                    if current_chunk:
                        chunks.append(current_chunk)
                    current_chunk = para + "\n\n"
                    current_tokens = para_tokens
                else:
                    current_chunk += para + "\n\n"
                    current_tokens += para_tokens
        
        if current_chunk:
            chunks.append(current_chunk)
        
        return chunks
    
    def translate_chunk(self, text: str, context: str = "") -> str:
        """
        翻译单个文本块
        context: 前文内容，用于保持上下文连贯性
        """
        prompt = f"""你是一个专业的英译中翻译专家。请按照以下要求翻译：

1. **完整翻译**：不要总结、不要省略、不要扩写，严格按照原文翻译
2. **专有名词处理**：
   - 人名：中文翻译后用括号标注英文原文，例如：理查德·D·沃尔夫 (Richard D. Wolff)
   - 地名：中文翻译后用括号标注英文原文，例如：纽约 (New York)
   - 组织机构名：中文翻译后用括号标注英文原文，例如：产业工业组织大会 (CIO)
   - 专业术语：首次出现时标注英文，例如：工人自我管理企业 (WSDE)
3. **格式保持**：保持原文的段落结构
4. **脚注和注释**：用[注1]、[注2]等形式标记，翻译内容用斜体或小字号格式

{f"前文参考（保持翻译连贯性）：{context[-500:]}" if context else ""}

请翻译以下英文文本：

{text}

翻译："""

        try:
            response = Generation.call(
                model=self.model,
                prompt=prompt,
                max_tokens=4000,
                temperature=0.3,  # 较低的温度保证翻译准确性
                top_p=0.8
            )
            
            if response.status_code == 200:
                return response.output.text.strip()
            else:
                print(f"翻译错误: {response.code} - {response.message}")
                return text  # 返回原文
                
        except Exception as e:
            print(f"翻译异常: {str(e)}")
            return text
    
    def check_translation(self, original: str, translated: str) -> Dict:
        """
        检查翻译质量
        返回: {"is_good": bool, "issues": list, "improved_translation": str}
        """
        prompt = f"""你是一个翻译质量检查专家。请检查以下翻译的质量：

原文：
{original}

译文：
{translated}

请检查以下方面：
1. 完整性：是否有遗漏内容
2. 准确性：翻译是否准确，有无误译
3. 专有名词：是否正确标注了英文原文
4. 流畅性：中文表达是否自然流畅

如果翻译质量合格，请回复：
合格

如果需要改进，请回复：
问题：[列出具体问题]
改进后的翻译：
[给出完整改进后的翻译]"""

        try:
            response = Generation.call(
                model=self.model,
                prompt=prompt,
                max_tokens=4000,
                temperature=0.3
            )
            
            if response.status_code == 200:
                result_text = response.output.text.strip()
                
                # 解析检查结果
                if "合格" in result_text and "改进" not in result_text:
                    return {
                        "is_good": True,
                        "issues": [],
                        "improved_translation": translated
                    }
                else:
                    # 提取改进后的翻译
                    improved = translated
                    if "改进后的翻译：" in result_text:
                        improved = result_text.split("改进后的翻译：")[-1].strip()
                    
                    issues = []
                    if "问题：" in result_text:
                        issues_text = result_text.split("问题：")[1].split("改进")[0]
                        issues = [line.strip() for line in issues_text.split("\n") if line.strip()]
                    
                    return {
                        "is_good": False,
                        "issues": issues,
                        "improved_translation": improved
                    }
            else:
                return {
                    "is_good": True,
                    "issues": ["检查失败，保留原翻译"],
                    "improved_translation": translated
                }
                
        except Exception as e:
            print(f"检查异常: {str(e)}")
            return {
                "is_good": True,
                "issues": [f"检查异常: {str(e)}"],
                "improved_translation": translated
            }
    
    def translate_document(self, pages_content: List[dict], 
                          progress_callback=None) -> List[dict]:
        """
        翻译整个文档
        pages_content: PDF提取的内容
        progress_callback: 进度回调函数
        返回: [{"page": 1, "original": "...", "translated": "..."}, ...]
        """
        translated_pages = []
        total_pages = len(pages_content)
        
        for idx, page_data in enumerate(pages_content):
            page_num = page_data["page"]
            text = page_data["text"]
            
            if progress_callback:
                progress_callback(idx + 1, total_pages, f"正在翻译第 {page_num} 页...")
            
            # 获取上下文（前一页的翻译）
            context = ""
            if translated_pages:
                context = translated_pages[-1]["translated"]
            
            # 分块翻译
            chunks = self.split_text_by_tokens(text, max_tokens=3500)
            translated_chunks = []
            
            for chunk_idx, chunk in enumerate(chunks):
                # 翻译
                translated = self.translate_chunk(chunk, context)
                
                # 检查
                check_result = self.check_translation(chunk, translated)
                
                # 使用改进版本（如果有）
                final_translation = check_result["improved_translation"]
                translated_chunks.append(final_translation)
                
                # 更新上下文
                context = final_translation
                
                # 避免API限流
                time.sleep(0.5)
            
            translated_page = {
                "page": page_num,
                "original": text,
                "translated": "\n\n".join(translated_chunks),
                "chunks_count": len(chunks)
            }
            
            translated_pages.append(translated_page)
            print(f"✓ 第 {page_num} 页翻译完成 ({len(chunks)} 块)")
        
        return translated_pages
