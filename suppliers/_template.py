"""
新供应商解析器模板

使用步骤:
1. 复制此文件并重命名 (如: suppliers/abc.py)
2. 修改 ABCSupplierParser 类名为你的供应商名
3. 实现所有抽象方法
4. 在文件末尾添加注册代码
5. 将CSV文件放入 import/ 目录
6. 运行: python main.py 或 python main.py YOUR_SUPPLIER_NAME
"""

import pandas as pd

from suppliers.base import BaseSupplierParser
from models import ScientificTemplateProduct, Size
from utils import safe_str


class ABCSupplierParser(BaseSupplierParser):
    """ABC 供应商数据解析器 - 请修改为你的供应商名称"""
    
    @property
    def supplier_name(self) -> str:
        """供应商标识名称（唯一）"""
        return "ABC"
    
    @property
    def file_pattern(self) -> str:
        """文件名匹配模式，用于自动检测"""
        return "ABC*.csv"  # 匹配 ABC 开头的CSV文件
    
    def parse_product(self, row: pd.Series) -> ScientificTemplateProduct:
        """
        将CSV行数据映射到产品对象
        
        Args:
            row: CSV的一行数据（pandas Series）
        
        Returns:
            ScientificTemplateProduct 对象
        
        TODO: 根据你的CSV字段修改映射逻辑
        """
        return ScientificTemplateProduct(
            # 基本信息
            parent=safe_str(row.get('product_id', '')),  # 修改为你的产品ID字段
            title=safe_str(row.get('product_name', '')),  # 修改为你的产品名称字段
            
            # 供应商和物流
            supplier=self.supplier_name,
            currency="USD",  # 根据实际情况修改
            shipping="Standard",  # 根据实际情况修改
            
            # 根据实际CSV字段继续映射其他字段...
            # additional_names=safe_str(row.get('your_field', '')),
            # host_full=safe_str(row.get('your_field', '')),
            # 等等...
        )
    
    def get_discount(self, list_price_str: str) -> str:
        """
        计算折扣率
        
        Args:
            list_price_str: 标价字符串
        
        Returns:
            折扣率字符串 (如 "0.15" 表示15%折扣)
        
        TODO: 实现你的折扣规则
        """
        try:
            list_price = float(list_price_str)
        except (ValueError, TypeError):
            return "0.00"
        
        # 示例：统一10%折扣
        return "0.10"
    
    def parse_sizes(self, row: pd.Series) -> list[Size]:
        """
        从CSV行数据中提取所有规格
        
        Args:
            row: CSV的一行数据
        
        Returns:
            Size 对象列表
        
        TODO: 根据你的CSV结构调整规格解析逻辑
        """
        sizes = []
        
        # 示例：假设CSV中有 size1, price1, size2, price2 等字段
        for i in range(1, 21):  # 最多支持20个规格
            size_val = safe_str(row.get(f'size{i}', ''))
            if not size_val:
                continue
            
            list_price_str = safe_str(row.get(f'price{i}', ''))
            if not list_price_str:
                continue
            
            # 计算折扣和转移价格
            discount = self.get_discount(list_price_str)
            transfer_price = self.calculate_transfer_price(list_price_str, discount)
            
            sizes.append(Size(
                size=size_val,
                list_price=list_price_str,
                discount=discount,
                transfer_price=transfer_price
            ))
        
        return sizes
    
    def validate_row(self, row: pd.Series) -> bool:
        """
        验证数据行是否有效
        
        Args:
            row: CSV的一行数据
        
        Returns:
            True 表示有效，False 表示跳过该行
        
        TODO: 实现你的数据验证逻辑
        """
        # 示例：必须有产品ID
        product_id = safe_str(row.get('product_id', ''))
        return bool(product_id)


# ========== 重要：注册供应商解析器 ==========
from suppliers.base import SupplierRegistry
# SupplierRegistry.register(ABCSupplierParser())
