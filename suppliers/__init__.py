"""供应商解析器包初始化 - 自动注册所有供应商"""

from suppliers.base import SupplierRegistry
import importlib
import pkgutil


def auto_register_suppliers():
    """自动发现并注册所有供应商解析器"""
    # 导入所有供应商模块
    import suppliers
    
    for importer, modname, ispkg in pkgutil.iter_modules(
        suppliers.__path__, 
        suppliers.__name__ + "."
    ):
        if modname.endswith('.base'):
            continue  # 跳过基类模块
        
        try:
            importlib.import_module(modname)
        except Exception as e:
            print(f"⚠ 警告: 无法加载供应商模块 {modname}: {e}")


# 自动注册
auto_register_suppliers()
