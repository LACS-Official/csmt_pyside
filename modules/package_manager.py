import subprocess
import json
import re
import os

class PackageManager:
    def __init__(self):
        self.package_managers = [
            {
                "name": "pip",
                "language": "Python",
                "commands": {
                    "list": ["pip", "list", "--format=json"],
                    "search": ["pip", "search"],
                    "install": ["pip", "install"],
                    "update": ["pip", "install", "--upgrade"],
                    "uninstall": ["pip", "uninstall", "-y"],
                    "check": ["pip", "check"],
                    "show": ["pip", "show", "--format=json"]
                }
            },
            {
                "name": "npm",
                "language": "JavaScript/Node.js",
                "commands": {
                    "list": ["npm", "list", "--json"],
                    "search": ["npm", "search"],
                    "install": ["npm", "install"],
                    "update": ["npm", "update"],
                    "uninstall": ["npm", "uninstall"],
                    "check": ["npm", "outdated"],
                    "show": ["npm", "show", "--json"]
                }
            },
            {
                "name": "yarn",
                "language": "JavaScript/Node.js",
                "commands": {
                    "list": ["yarn", "list", "--json"],
                    "search": ["yarn", "search"],
                    "install": ["yarn", "add"],
                    "update": ["yarn", "upgrade"],
                    "uninstall": ["yarn", "remove"],
                    "check": ["yarn", "outdated"],
                    "show": ["yarn", "info", "--json"]
                }
            },
            {
                "name": "composer",
                "language": "PHP",
                "commands": {
                    "list": ["composer", "show", "--format=json"],
                    "search": ["composer", "search"],
                    "install": ["composer", "require"],
                    "update": ["composer", "update"],
                    "uninstall": ["composer", "remove"],
                    "check": ["composer", "check"],
                    "show": ["composer", "show", "--format=json"]
                }
            },
            {
                "name": "gem",
                "language": "Ruby",
                "commands": {
                    "list": ["gem", "list", "--json"],
                    "search": ["gem", "search"],
                    "install": ["gem", "install"],
                    "update": ["gem", "update"],
                    "uninstall": ["gem", "uninstall", "-a", "-x"],
                    "check": ["gem", "outdated"],
                    "show": ["gem", "info", "--json"]
                }
            }
        ]

    def get_available_managers(self):
        available = []
        for manager in self.package_managers:
            try:
                subprocess.check_output([manager["commands"]["list"][0], "--version"], stderr=subprocess.STDOUT, universal_newlines=True)
                available.append(manager)
            except (subprocess.CalledProcessError, FileNotFoundError):
                pass
        return available

    def run_command(self, manager, command, args=[]):
        if manager not in [m["name"] for m in self.package_managers]:
            return {"success": False, "error": f"不支持的包管理器: {manager}"}

        for m in self.package_managers:
            if m["name"] == manager:
                cmd = m["commands"].get(command)
                if not cmd:
                    return {"success": False, "error": f"不支持的命令: {command}"}
                
                full_cmd = cmd + args
                try:
                    output = subprocess.check_output(full_cmd, stderr=subprocess.STDOUT, universal_newlines=True)
                    return {"success": True, "output": output}
                except subprocess.CalledProcessError as e:
                    return {"success": False, "error": e.output}
                except FileNotFoundError:
                    return {"success": False, "error": f"包管理器 {manager} 未安装"}

    def get_installed_packages(self, manager):
        result = self.run_command(manager, "list")
        if not result["success"]:
            return []

        try:
            if manager == "pip":
                packages = json.loads(result["output"])
                return [{
                    "name": p["name"],
                    "version": p["version"],
                    "manager": manager
                } for p in packages]
            elif manager == "npm":
                data = json.loads(result["output"])
                packages = []
                if "dependencies" in data:
                    for name, info in data["dependencies"].items():
                        packages.append({
                            "name": name,
                            "version": info.get("version", ""),
                            "manager": manager
                        })
                return packages
            elif manager == "yarn":
                data = json.loads(result["output"])
                packages = []
                if "type" in data and data["type"] == "tree":
                    def parse_yarn_tree(node):
                        package = {
                            "name": node["name"],
                            "version": node["version"],
                            "manager": manager
                        }
                        packages.append(package)
                        if "children" in node:
                            for child in node["children"]:
                                parse_yarn_tree(child)
                    parse_yarn_tree(data["data"])
                return packages
            elif manager == "composer":
                data = json.loads(result["output"])
                packages = []
                if "installed" in data:
                    for package in data["installed"]:
                        packages.append({
                            "name": package["name"],
                            "version": package["version"],
                            "manager": manager
                        })
                return packages
            elif manager == "gem":
                data = json.loads(result["output"])
                packages = []
                for name, info in data.items():
                    packages.append({
                        "name": name,
                        "version": info[0],
                        "manager": manager
                    })
                return packages
        except json.JSONDecodeError:
            pass
        except KeyError:
            pass

        return []

    def search_packages(self, manager, keyword):
        result = self.run_command(manager, "search", [keyword])
        if not result["success"]:
            return []

        packages = []
        if manager == "pip":
            lines = result["output"].split("\n")
            for line in lines:
                if line.strip():
                    parts = line.split()
                    if len(parts) >= 2:
                        packages.append({
                            "name": parts[0],
                            "version": parts[1].strip("()"),
                            "manager": manager
                        })
        elif manager == "npm":
            try:
                data = json.loads(result["output"])
                for pkg in data:
                    packages.append({
                        "name": pkg["name"],
                        "version": pkg["version"],
                        "manager": manager
                    })
            except json.JSONDecodeError:
                pass

        return packages[:100]

    def install_package(self, manager, package_name, version=""):
        args = [package_name]
        if version:
            if manager in ["pip", "composer"]:
                args[0] += f"=={version}"
            elif manager in ["npm", "yarn"]:
                args[0] += f"@{version}"
        return self.run_command(manager, "install", args)

    def update_package(self, manager, package_name=""):
        args = []
        if package_name:
            args.append(package_name)
        return self.run_command(manager, "update", args)

    def uninstall_package(self, manager, package_name):
        return self.run_command(manager, "uninstall", [package_name])

    def get_package_info(self, manager, package_name):
        result = self.run_command(manager, "show", [package_name])
        if not result["success"]:
            return {}

        try:
            if manager == "pip":
                info = json.loads(result["output"])[0]
                return {
                    "name": info["name"],
                    "version": info["version"],
                    "description": info.get("summary", ""),
                    "homepage": info.get("home-page", ""),
                    "author": info.get("author", ""),
                    "license": info.get("license", ""),
                    "dependencies": info.get("requires", []),
                    "manager": manager
                }
            elif manager == "npm":
                info = json.loads(result["output"])
                return {
                    "name": info["name"],
                    "version": info["version"],
                    "description": info.get("description", ""),
                    "homepage": info.get("homepage", ""),
                    "author": info.get("author", {}).get("name", ""),
                    "license": info.get("license", ""),
                    "dependencies": list(info.get("dependencies", {}).keys()),
                    "manager": manager
                }
            elif manager == "yarn":
                info = json.loads(result["output"])
                return {
                    "name": info["name"],
                    "version": info["version"],
                    "description": info.get("description", ""),
                    "homepage": info.get("homepage", ""),
                    "author": info.get("author", {}).get("name", ""),
                    "license": info.get("license", ""),
                    "dependencies": list(info.get("dependencies", {}).keys()),
                    "manager": manager
                }
            elif manager == "composer":
                info = json.loads(result["output"])
                return {
                    "name": info["name"],
                    "version": info["version"],
                    "description": info.get("description", ""),
                    "homepage": info.get("homepage", ""),
                    "author": info.get("authors", [{}])[0].get("name", ""),
                    "license": info.get("license", ""),
                    "dependencies": list(info.get("require", {}).keys()),
                    "manager": manager
                }
            elif manager == "gem":
                info = json.loads(result["output"])
                return {
                    "name": info["name"],
                    "version": info["version"],
                    "description": info.get("description", ""),
                    "homepage": info.get("homepage", ""),
                    "author": info.get("authors", [""])[0],
                    "license": info.get("license", ""),
                    "dependencies": list(info.get("dependencies", {}).keys()),
                    "manager": manager
                }
        except json.JSONDecodeError:
            pass
        except KeyError:
            pass

        return {}

    def check_updates(self, manager):
        result = self.run_command(manager, "check")
        if not result["success"]:
            return []

        updates = []
        if manager == "pip":
            lines = result["output"].split("\n")
            for line in lines:
                if "pip" in line and "has requirement" in line:
                    parts = line.split()
                    if len(parts) >= 7:
                        updates.append({
                            "name": parts[0],
                            "current_version": parts[4],
                            "latest_version": parts[6],
                            "manager": manager
                        })
        elif manager == "npm":
            try:
                data = json.loads(result["output"])
                for name, info in data.items():
                    updates.append({
                        "name": name,
                        "current_version": info["current"],
                        "latest_version": info["latest"],
                        "manager": manager
                    })
            except json.JSONDecodeError:
                pass
        elif manager == "yarn":
            lines = result["output"].split("\n")
            for line in lines:
                if line.strip() and not line.startswith("Package") and not line.startswith("─"):
                    parts = line.split()
                    if len(parts) >= 3:
                        updates.append({
                            "name": parts[0],
                            "current_version": parts[1],
                            "latest_version": parts[2],
                            "manager": manager
                        })
        elif manager == "composer":
            lines = result["output"].split("\n")
            for line in lines:
                if line.strip() and "requires update" in line:
                    parts = line.split()
                    if len(parts) >= 6:
                        updates.append({
                            "name": parts[0],
                            "current_version": parts[2],
                            "latest_version": parts[5],
                            "manager": manager
                        })
        elif manager == "gem":
            lines = result["output"].split("\n")
            for line in lines:
                if line.strip() and not line.startswith(""):
                    parts = line.split()
                    if len(parts) >= 3:
                        updates.append({
                            "name": parts[0],
                            "current_version": parts[1],
                            "latest_version": parts[2],
                            "manager": manager
                        })

        return updates
