"""MyBioSource (MBS) 供应商解析器"""

import pandas as pd

from suppliers.base import BaseSupplierParser
from models import ScientificTemplateProduct, Size
from utils import safe_str


class MBSSupplierParser(BaseSupplierParser):
    """MyBioSource 供应商数据解析器"""

    @property
    def supplier_name(self) -> str:
        return "MBS"

    @property
    def file_pattern(self) -> str:
        return "MBS*.csv"

    def parse_product(self, row: pd.Series) -> ScientificTemplateProduct:
        """将MBS CSV行数据映射到ScientificTemplateProduct"""
        return ScientificTemplateProduct(
            # 基本信息
            parent=safe_str(row.get('catalog_number', '')),
            title=safe_str(row.get('products_full_name', '')),

            # 供应商和物流
            supplier=self.supplier_name,
            currency="USD",
            shipping="Blue Ice",
            ce_ivd="RUO",
            is_academic_price="1",

            # 产品名称
            additional_names=safe_str(row.get('other_gene_names', '')),

            # 克隆信息
            clone=safe_str(row.get('clone', '')),
            clonality=safe_str(row.get('clonality', '')),

            # 产品信息
            concentration=safe_str(row.get('concentration', '')),
            datasheet_url=safe_str(row.get('products_url', '')),
            formulation=safe_str(row.get('Formulation', '')),
            storage_conditions=safe_str(row.get('storage_stability', '')),

            # 宿主和反应性
            host_full=safe_str(row.get('host', '')),
            reactivities_full=safe_str(row.get('reactivity', '')),

            # 描述和数据库
            long_description=safe_str(row.get('LongDescription', '')),
            uniprot=safe_str(row.get('uniprot', '')),
            synonyms=safe_str(row.get('synonyms', ''))
        )

    def get_discount(self, list_price_str: str) -> str:
        """
        MBS折扣规则：
        - 价格 <= $2499: 折扣 15%
        - 价格 $2500-$4999: 折扣 10%
        - 价格 >= $5000: 折扣 5%
        """
        try:
            list_price = float(list_price_str)
        except (ValueError, TypeError):
            exit("Invalid list price")

        if list_price <= 2499:
            return "0.15"
        elif list_price <= 4999:
            return "0.10"
        else:
            return "0.05"

    def parse_sizes(self, row: pd.Series) -> list[Size]:
        """从MBS行数据中提取所有有效的Size对象"""
        sizes = []
        products_type = safe_str(row.get('products_type', ''))
        additional_discount = "0.00"

        for i in range(1, 21):
            size_val = safe_str(row.get(f'size{i}', '1 Unit').replace("INQUIRE", "1 Unit"))

            # ELISA产品5x/10x包装额外折扣
            if ("5x" in size_val[:3] or "10x" in size_val[:3]) and "ELISA" in products_type.upper():
                additional_discount = "0.05"

            if not size_val:
                continue

            list_price_str = safe_str(row.get(f'price{i}', '0').replace("INQUIRE", "0"))

            # 计算折扣
            discount = self.get_discount(list_price_str)
            discount = str(round(float(discount) + float(additional_discount), 2))

            # 计算转移价格
            transfer_price_str = self.calculate_transfer_price(list_price_str, discount)

            sizes.append(Size(
                size=size_val,
                list_price=list_price_str,
                discount=discount,
                transfer_price=transfer_price_str
            ))

        return sizes

    def validate_row(self, row: pd.Series) -> bool:
        """验证MBS数据行是否有效"""
        catalog_number = safe_str(row.get('catalog_number', ''))
        return bool(catalog_number)  # 必须有目录号


# 自动注册到供应商注册中心
from suppliers.base import SupplierRegistry

SupplierRegistry.register(MBSSupplierParser())
