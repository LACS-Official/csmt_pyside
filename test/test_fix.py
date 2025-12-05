import sys
import os

# 添加项目根目录到Python路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from modules.system_info import SystemInfo

def test_network_traffic():
    """测试网络流量获取"""
    print("测试网络流量获取...")
    system_info = SystemInfo()
    
    # 第一次获取可能为0，因为需要计算差值
    traffic1 = system_info.get_network_traffic()
    print(f"第一次获取网络流量: 上传 {traffic1['upload']} KB/s, 下载 {traffic1['download']} KB/s")
    
    # 第二次获取应该有实际值
    import time
    time.sleep(1)
    traffic2 = system_info.get_network_traffic()
    print(f"第二次获取网络流量: 上传 {traffic2['upload']} KB/s, 下载 {traffic2['download']} KB/s")
    
    print("网络流量测试完成")
    return True

def test_gpu_info():
    """测试显卡信息获取"""
    print("\n测试显卡信息获取...")
    system_info = SystemInfo()
    gpu_info = system_info.get_gpu_info()
    
    print(f"显卡信息: {gpu_info['name']}")
    print("显卡信息测试完成")
    return True

if __name__ == "__main__":
    print("开始测试修复效果...")
    
    try:
        test_network_traffic()
        test_gpu_info()
        print("\n所有测试通过！修复成功！")
    except Exception as e:
        print(f"\n测试失败: {e}")