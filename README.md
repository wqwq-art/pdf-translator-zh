# PDF智能翻译器

一个基于千问大模型的PDF翻译工具，支持文本型和扫描版PDF的完整翻译。

## 🚀 快速开始

### 1. 安装依赖
```bash
pip install dashscope PyMuPDF easyocr python-docx tiktoken pillow numpy
```

### 2. 配置API密钥
复制 config_example.py 为 config.py，并填入千问API密钥：
```python
QWEN_API_KEY = "sk-your-key-here"
```

### 3. 运行程序
```bash
python main_gui.py
```

## 功能特点

- ✅ 支持文本型和扫描版PDF
- ✅ 使用千问大模型翻译
- ✅ 专有名词自动标注英文
- ✅ 脚注注释特殊处理
- ✅ 完整翻译不省略

## 使用

1. 输入API密钥
2. 选择PDF文件
3. 选择输出位置
4. 点击"开始翻译"
