import cv2
import serial
import time
# 导入qr_tool中的二维码识别函数
from qr_tool import R2_read

# ===================== 配置参数（根据实际修改）=====================
CAMERA_INDEX = 0  # 摄像头索引（0/1/2）
SERIAL_PORT = "COM3"  # STM32串口端口（Windows：COMx，Mac/Linux：/dev/ttyUSB0）
BAUDRATE = 9600  # 波特率，必须与STM32一致
LED_ON_CMD = b'1'  # 亮灯指令（字节类型）
LED_OFF_CMD = b'0'  # 灭灯指令

# 初始化串口（防重复打开）
def init_serial():
    try:
        ser = serial.Serial(SERIAL_PORT, BAUDRATE, timeout=1)
        time.sleep(0.5)  # 串口初始化延迟
        print(f"[成功] 串口已打开：{SERIAL_PORT}")  
        return ser
    except Exception as e:
        print(f"[失败] 串口打开失败：{e}")  
        return None

# 二维码识别+串口控制（利用qr_tool的R2_read函数）
def qr_control_led():
    # 初始化串口
    ser = init_serial()
    if ser is None:
        return
    
    # 初始化摄像头（唯一的摄像头实例）
    cap = cv2.VideoCapture(CAMERA_INDEX)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
    if not cap.isOpened():
        print("[失败] 摄像头打开失败")  
        ser.close()
        return
    
    print("[成功] 摄像头已启动，开始识别二维码...")  
    print("提示：识别到111.0→亮灯，识别到100.0→灭灯（按q退出）") 
    
    # 记录上一次发送的指令，避免重复发送
    last_cmd = None
    
    while True:
        ret, frame = cap.read()
        if not ret:
            print("[失败] 无法读取摄像头画面")  
            break
        
        # 将主函数读取的帧传入R2_read
        qr_data = R2_read(frame)
        
        current_cmd = None
        # 判断识别结果，确定指令（适配R2_read返回的float类型）
        if qr_data == 111.0:
            current_cmd = LED_ON_CMD
            print(f"\n识别到二维码：{qr_data}")
        elif qr_data == 100.0:
            current_cmd = LED_OFF_CMD
            print(f"\n识别到二维码：{qr_data}")

        # 发送指令（仅当指令变化时发送，避免刷屏）
        if current_cmd is not None and current_cmd != last_cmd:
            try:
                ser.write(current_cmd)
                # 读取STM32回显，验证发送成功
                echo = ser.readline().decode('utf-8').strip()
                print(f"[成功] 发送指令：{current_cmd.decode()} → STM32回显：{echo}")  
                last_cmd = current_cmd
            except Exception as e:
                print(f"[失败] 指令发送失败：{e}")  
        
        # 显示摄像头画面
        cv2.imshow('QR Code LED Control', frame)
        # 按q退出
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    # 释放资源 
    cap.release()
    cv2.destroyAllWindows()
    ser.close()
    print("[成功] 程序退出，资源已释放") 

if __name__ == "__main__":
    qr_control_led()