import winapps

# 查看 winapps 模块的可用属性和方法
print("Winapps module attributes:")
for attr in dir(winapps):
    if not attr.startswith('_'):
        print(f"  {attr}")
