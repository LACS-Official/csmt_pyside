import subprocess
import re
import os

class DevEnvDetector:
    def __init__(self):
        self.environments = [
            {"name": "Java", "commands": ["java", "-version"], "pattern": r"version\"(.*?)\"", "type": "interpreter"},
            {"name": "Python", "commands": ["python", "--version"], "pattern": r"Python (.*?)", "type": "interpreter"},
            {"name": "Python3", "commands": ["python3", "--version"], "pattern": r"Python (.*?)", "type": "interpreter"},
            {"name": "Node.js", "commands": ["node", "--version"], "pattern": r"v(.*?)", "type": "interpreter"},
            {"name": "npm", "commands": ["npm", "--version"], "pattern": r"(.*?)", "type": "package_manager"},
            {"name": "PHP", "commands": ["php", "--version"], "pattern": r"PHP (.*?) ", "type": "interpreter"},
            {"name": "Composer", "commands": ["composer", "--version"], "pattern": r"Composer version (.*?) ", "type": "package_manager"},
            {"name": "Git", "commands": ["git", "--version"], "pattern": r"git version (.*?)", "type": "tool"},
            {"name": "GCC", "commands": ["gcc", "--version"], "pattern": r"gcc (.*?) ", "type": "compiler"},
            {"name": "G++", "commands": ["g++", "--version"], "pattern": r"g\+\+ (.*?) ", "type": "compiler"},
            {"name": "MSVC", "commands": ["cl", "/version"], "pattern": r"Version (.*?)", "type": "compiler"},
            {"name": "CMake", "commands": ["cmake", "--version"], "pattern": r"cmake version (.*?)", "type": "build_system"},
            {"name": "Maven", "commands": ["mvn", "--version"], "pattern": r"Apache Maven (.*?) ", "type": "build_system"},
            {"name": "Gradle", "commands": ["gradle", "--version"], "pattern": r"Gradle (.*?) ", "type": "build_system"},
            {"name": "Yarn", "commands": ["yarn", "--version"], "pattern": r"(.*?)", "type": "package_manager"},
            {"name": "pnpm", "commands": ["pnpm", "--version"], "pattern": r"(.*?)", "type": "package_manager"}
        ]

    def detect_environment(self, env_config):
        """检测单个开发环境"""
        result = {
            "name": env_config["name"],
            "type": env_config["type"],
            "installed": False,
            "version": "",
            "path": ""
        }

        try:
            # 尝试运行命令获取版本
            output = subprocess.check_output(env_config["commands"], stderr=subprocess.STDOUT, universal_newlines=True)
            result["installed"] = True

            # 提取版本号
            if env_config["pattern"]:
                match = re.search(env_config["pattern"], output)
                if match:
                    result["version"] = match.group(1)

            # 尝试获取可执行文件路径
            if os.name == 'nt':
                path_output = subprocess.check_output(["where", env_config["commands"][0]], universal_newlines=True)
                result["path"] = path_output.strip().split('\n')[0] if path_output else ""
            else:
                path_output = subprocess.check_output(["which", env_config["commands"][0]], universal_newlines=True)
                result["path"] = path_output.strip() if path_output else ""

        except (subprocess.CalledProcessError, FileNotFoundError):
            # 命令执行失败，环境未安装
            pass

        return result

    def detect_all_environments(self):
        """检测所有支持的开发环境"""
        detected_environments = []
        for env_config in self.environments:
            detected_environments.append(self.detect_environment(env_config))
        return detected_environments

    def filter_environments(self, environments, env_type=None, installed_only=False):
        """过滤环境列表"""
        filtered = environments
        if env_type:
            filtered = [env for env in filtered if env["type"] == env_type]
        if installed_only:
            filtered = [env for env in filtered if env["installed"]]
        return filtered

    def get_environment_stats(self, environments):
        """获取环境统计信息"""
        total = len(environments)
        installed = sum(1 for env in environments if env["installed"])
        by_type = {}
        for env in environments:
            if env["type"] not in by_type:
                by_type[env["type"]] = {"total": 0, "installed": 0}
            by_type[env["type"]]["total"] += 1
            if env["installed"]:
                by_type[env["type"]]["installed"] += 1
        
        return {
            "total": total,
            "installed": installed,
            "not_installed": total - installed,
            "by_type": by_type
        }
