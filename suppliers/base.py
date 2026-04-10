"""供应商解析器模块 - 支持多供应商插件化扩展"""

from abc import ABC, abstractmethod
import pandas as pd

from models import ScientificTemplateProduct, ScientificSize


class BaseSupplierParser(ABC):
    """供应商解析器基类 - 所有供应商解析器必须实现此接口"""
    
    @property
    @abstractmethod
    def supplier_name(self) -> str:
        """供应商名称标识"""
        pass
    
    @property
    @abstractmethod
    def file_pattern(self) -> str:
        """文件匹配模式，如 '*.csv' 或 'MBS*.csv'"""
        pass
    
    @abstractmethod
    def parse_product(self, row: pd.Series) -> ScientificTemplateProduct:
        """将CSV行数据映射到产品对象"""
        pass
    
    @abstractmethod
    def parse_sizes(self, row: pd.Series) -> list:
        """将CSV行数据映射到规格列表"""
        pass
    
    def get_discount(self, list_price_str: str) -> str:
        """
        计算折扣率（可选重写）
        默认返回空字符串，由子类实现具体逻辑
        """
        return ""
    
    def calculate_transfer_price(self, list_price_str: str, discount_str: str) -> str:
        """
        计算转移价格（可选重写）
        默认公式：transfer_price = list_price * (1 - discount)
        """
        try:
            if not list_price_str or not discount_str:
                return ""
            list_price = float(list_price_str)
            discount = float(discount_str)
            transfer_price = list_price * (1 - discount)
            return str(round(transfer_price, 2))
        except (ValueError, TypeError):
            return ""
    
    def validate_row(self, row: pd.Series) -> bool:
        """
        验证数据行是否有效（可选重写）
        默认返回True，子类可实现自定义验证逻辑
        """
        return True


class SupplierRegistry:
    """供应商注册中心 - 管理所有可用的供应商解析器"""
    
    _parsers: dict[str, BaseSupplierParser] = {}
    
    @classmethod
    def register(cls, parser: BaseSupplierParser):
        """注册供应商解析器"""
        cls._parsers[parser.supplier_name.lower()] = parser
        print(f"✓ 已注册供应商解析器: {parser.supplier_name}")
    
    @classmethod
    def get_parser(cls, supplier_name: str) -> BaseSupplierParser | None:
        """获取指定供应商的解析器"""
        return cls._parsers.get(supplier_name.lower())
    
    @classmethod
    def list_suppliers(cls) -> list[str]:
        """列出所有已注册的供应商"""
        return list(cls._parsers.keys())
    
    @classmethod
    def auto_detect(cls, filename: str) -> BaseSupplierParser | None:
        """根据文件名自动检测供应商"""
        for parser in cls._parsers.values():
            import fnmatch
            if fnmatch.fnmatch(filename.lower(), parser.file_pattern.lower()):
                return parser
        return None
