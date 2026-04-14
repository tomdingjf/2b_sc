"""供应商解析器模块 - 支持多供应商插件化扩展"""

from abc import ABC, abstractmethod
from typing import Any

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
    def parse_product(self, row: dict[str, Any]) -> ScientificTemplateProduct:
        """将CSV行数据映射到产品对象"""
        pass

    @abstractmethod
    def parse_product_sizes(self, row: dict[str, Any]) -> list:
        """将CSV行数据映射到规格列表"""
        pass

    def validate_row(self, row: dict[str, Any]) -> bool:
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
