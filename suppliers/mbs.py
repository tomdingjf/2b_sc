"""MyBioSource (MBS) 供应商解析器"""
from suppliers.base import SupplierRegistry
from typing import Any
import pandas as pd

from suppliers.base import BaseSupplierParser
from models import ScientificTemplateProduct, Size


class MBSSupplierParser(BaseSupplierParser):
    """MyBioSource 供应商数据解析器"""

    @property
    def supplier_name(self) -> str:
        return "MBS"

    @property
    def file_pattern(self) -> str:
        return "MBS*.csv"

    @staticmethod
    def clean_value(value: Any) -> str:
        """清洗单个值"""
        if pd.isna(value):
            return ""
        result = str(value).strip()
        if result.upper() in ("N/A", "NULL", "NONE"):
            return ""
        return result

    def clean_row(self, row: dict[str, Any]) -> dict[str, str]:
        """清洗整行数据"""
        return {key: self.clean_value(value) for key, value in row.items()}

    def parse_product(self, row: dict[str, Any]) -> ScientificTemplateProduct:
        """将MBS CSV行数据映射到ScientificTemplateProduct"""
        cleaned_row = self.clean_row(row)

        return ScientificTemplateProduct(
            # 基本信息
            parent=cleaned_row['catalog_number'],
            title=cleaned_row['products_full_name'],

            # 供应商和物流
            supplier=self.supplier_name,
            currency="USD",
            shipping="Blue Ice",
            ce_ivd="RUO",
            is_academic_price="1",

            # 产品名称
            additional_names=cleaned_row['other_gene_names'],

            # 克隆信息
            clone=cleaned_row['clone'],
            clonality=cleaned_row['clonality'],

            # 产品信息
            concentration=cleaned_row['concentration'],
            datasheet_url=cleaned_row['products_url'],
            # formulation=cleaned_row['Formulation'],
            storage_conditions=cleaned_row['storage_stability'],

            # 宿主和反应性
            host_full=cleaned_row['host'],
            reactivities_full=cleaned_row['reactivity'],

            # 描述和数据库
            # long_description=cleaned_row['LongDescription'],
            # uniprot=cleaned_row['uniprot'],
            # synonyms=cleaned_row['synonyms']
        )

    def get_discount(self, list_price_str: str) -> str:
        """
        MBS折扣规则：
        - 价格 <= $2499: 折扣 15%
        - 价格 $2500-$4999: 折扣 10%
        - 价格 >= $5000: 折扣 5%
        """
        try:
            cleaned_price = Size.clean_price(list_price_str)
            list_price = float(cleaned_price)
        except (ValueError, TypeError):
            exit("Invalid list price")

        if list_price <= 2499:
            return "0.15"
        elif list_price <= 4999:
            return "0.10"
        else:
            return "0.05"

    def parse_product_sizes(self, row: dict[str, Any]) -> list[Size]:
        """从MBS行数据中提取所有有效的Size对象"""
        cleaned = self.clean_row(row)
        sizes = []
        products_type = cleaned.get('products_type', '')
        additional_discount = "0.00"

        for i in range(1, 21):
            size_val = cleaned.get(f'size{i}', '1 Unit').replace("INQUIRE", "1 Unit")

            # ELISA产品5x/10x包装额外折扣
            if ("5x" in size_val[:3] or "10x" in size_val[:3]) and "ELISA" in products_type.upper():
                additional_discount = "0.05"

            if not size_val:
                continue

            list_price_str = cleaned.get(f'price{i}', '0').replace("INQUIRE", "0")

            # 计算折扣
            discount = self.get_discount(list_price_str)
            discount = str(round(float(discount) + float(additional_discount), 2))

            sizes.append(Size.from_product_data(
                size=size_val,
                list_price=list_price_str,
                discount=discount,
            ))
        return sizes

    def validate_row(self, row: dict[str, Any]) -> bool:
        """验证MBS数据行是否有效,跳过无效行"""
        cleaned = self.clean_row(row)
        catalog_number = cleaned['catalog_number']
        return bool(catalog_number)  # 必须有目录号


SupplierRegistry.register(MBSSupplierParser())
