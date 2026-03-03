# R1_example.py
from qr_tool import R1_generate

# 测试生成一个内容为 111.0 的二维码
if __name__ == "__main__":
    qr_code_value = 111.0  # 要生成的二维码内容，必须是float类型
    R1_generate(qr_code_value)