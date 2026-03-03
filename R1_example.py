# 导入qr_tool中的R1_generate函数
from qr_tool import R1_generate

# 调用R1_generate生成内容为111的二维码（float类型传参）
if __name__ == "__main__":
    # 参数1：value=111.0（必须是float，对应二维码内容）
    # 参数2：qr_size=400（可选，二维码显示尺寸，默认400x400）
    # 参数3：keep_show=True（可选，True=按任意键关闭窗口，False=5秒自动关闭）
    R1_generate(value=100.0, qr_size=400, keep_show=True) 