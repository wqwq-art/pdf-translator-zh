import sys
import io
from pypdf import PdfReader

pdf_path = r"C:\Users\19618\Desktop\项目\pdf翻译器\Democracy at work  a cure for capitalism (Richard D. Wolff) (Z-Library) (1)-3-18.pdf"
output_path = r"C:\Users\19618\Desktop\项目\pdf翻译器\pdf_content.txt"

reader = PdfReader(pdf_path)

with open(output_path, 'w', encoding='utf-8') as f:
    f.write(f"Total pages: {len(reader.pages)}\n")
    f.write("\n" + "="*80 + "\n\n")
    
    for i, page in enumerate(reader.pages):
        text = page.extract_text()
        f.write(f"\n{'='*80}\n")
        f.write(f"PAGE {i+1}\n")
        f.write('='*80 + "\n\n")
        f.write(text)
        f.write("\n")

print(f"Content extracted to {output_path}")
