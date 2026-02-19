# PDF翻译器配置文件示例
# 复制此文件为 config.py 并填入你的实际配置

# 千问API密钥（必填）
# 获取方式：https://dashscope.console.aliyun.com/
QWEN_API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxx"

# 翻译模型设置
MAX_TOKENS_PER_CHUNK = 3500  # 每块最大token数（建议3000-4000）
TRANSLATION_MODEL = "qwen-max"  # 翻译使用的模型
CHECK_MODEL = "qwen-max"  # 检查使用的模型

# 可选模型：
# - qwen-max: 效果最好，成本较高
# - qwen-plus: 平衡性能和成本
# - qwen-turbo: 速度快，成本低

# OCR设置
OCR_LANGUAGE = ['en', 'zh']  # OCR支持的语言
OCR_GPU = False  # 是否使用GPU加速OCR
