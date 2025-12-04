#!/usr/bin/env python3
# 测试开发环境检测模块

from modules.dev_env_detector import DevEnvDetector

def test_dev_env_detector():
    try:
        # 创建检测实例
        detector = DevEnvDetector()
        print("成功创建 DevEnvDetector 实例")
        
        # 检测所有环境
        print("正在检测开发环境...")
        environments = detector.detect_all_environments()
        
        # 打印检测结果
        print("\n检测结果:")
        print("-" * 60)
        print(f"{'名称':<15} {'类型':<20} {'状态':<10} {'版本'}")
        print("-" * 60)
        
        for env in environments:
            status = "已安装" if env["installed"] else "未安装"
            version = env["version"] if env["version"] else ""
            print(f"{env['name']:<15} {env['type']:<20} {status:<10} {version}")
        
        # 打印统计信息
        stats = detector.get_environment_stats(environments)
        print("\n统计信息:")
        print(f"总数: {stats['total']}")
        print(f"已安装: {stats['installed']}")
        print(f"未安装: {stats['not_installed']}")
        
        print("\n开发环境检测模块测试成功!")
        return True
    except Exception as e:
        print(f"测试失败: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    test_dev_env_detector()
