import cv2
import serial
import time
from picamera2 import Picamera2  # 树莓派摄像头库
# 导入qr_tool中的二维码识别函数
from qr_tool import R2_read

# ===================== 树莓派配置参数（根据实际修改）=====================
SERIAL_PORT = "/dev/ttyAMA0"  # 树莓派硬件串口（外接USB转串口用/dev/ttyUSB0）
BAUDRATE = 9600  # 波特率，必须与STM32一致
LED_ON_CMD = b'1'  # 亮灯指令（字节类型）
LED_OFF_CMD = b'0'  # 灭灯指令
# 摄像头分辨率（太高容易导致摄像头卡死）
CAM_WIDTH = 640
CAM_HEIGHT = 480

# 树莓派串口初始化（解决权限/占用问题）
def init_serial():
    # 先赋予串口权限（临时生效，重启后需重新执行）
    try:
        import os
        os.system(f"sudo chmod 777 {SERIAL_PORT}")
    except:
        pass
    
    try:
        ser = serial.Serial(SERIAL_PORT, BAUDRATE, timeout=1)
        time.sleep(0.5)  # 串口初始化延迟
        print(f"[成功] 串口已打开：{SERIAL_PORT}")  
        return ser
    except Exception as e:
        print(f"[失败] 串口打开失败：{e}")  
        print(f"提示：1. 检查串口路径 2. 执行 sudo raspi-config 启用串口 3. 关闭串口控制台")
        return None

# 树莓派摄像头初始化
def init_camera():
    try:
        picam2 = Picamera2()
        # 配置摄像头（低延迟模式）
        config = picam2.create_preview_configuration(
            main={"size": (CAM_WIDTH, CAM_HEIGHT), "format": "BGR888"}
        )
        picam2.configure(config)
        picam2.start()
        time.sleep(1)  # 摄像头预热
        print(f"[成功] 树莓派摄像头已启动（{CAM_WIDTH}x{CAM_HEIGHT}）")
        return picam2
    except Exception as e:
        print(f"[失败] 摄像头初始化失败：{e}")
        print("提示：1. 启用摄像头（sudo raspi-config） 2. 检查摄像头连接")
        return None

# 二维码识别+串口控制（树莓派适配版）
def qr_control_led():
    # 初始化串口
    ser = init_serial()
    if ser is None:
        return
    
    # 初始化树莓派摄像头（替代cv2.VideoCapture）
    picam2 = init_camera()
    if picam2 is None:
        ser.close()
        return
    
    print("[成功] 开始识别二维码...")  
    print("提示：识别到111.0→亮灯，识别到100.0→灭灯（按q退出）") 
    
    # 记录上一次发送的指令，避免重复发送
    last_cmd = None
    
    while True:
        # 树莓派摄像头读取帧
        frame = picam2.capture_array()
        
        # 将帧传入R2_read识别二维码
        qr_data = R2_read(frame)
        
        current_cmd = None
        # 判断识别结果，确定指令
        if qr_data == 111.0:
            current_cmd = LED_ON_CMD
            print(f"\n识别到二维码：{qr_data}")
        elif qr_data == 100.0:
            current_cmd = LED_OFF_CMD
            print(f"\n识别到二维码：{qr_data}")

        # 发送指令（仅当指令变化时发送）
        if current_cmd is not None and current_cmd != last_cmd:
            try:
                ser.write(current_cmd)
                # 读取STM32回显
                echo = ser.readline().decode('utf-8', errors='ignore').strip()
                print(f"[成功] 发送指令：{current_cmd.decode()} → STM32回显：{echo}")  
                last_cmd = current_cmd
            except Exception as e:
                print(f"[失败] 指令发送失败：{e}")  
        
        # 显示摄像头画面（树莓派窗口优化）
        cv2.imshow('QR Code LED Control (Raspberry Pi)', frame)
        # 按q退出（树莓派按键响应优化）
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # 释放资源（树莓派特有清理）
    picam2.stop()
    cv2.destroyAllWindows()
    ser.close()
    print("[成功] 程序退出，资源已释放") 

# 树莓派权限保护
if __name__ == "__main__":
    try:
        qr_control_led()
    except KeyboardInterrupt:
        print("\n[手动终止] 程序已退出")
    except Exception as e:
        print(f"[程序异常] {e}")