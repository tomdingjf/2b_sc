"""数据模型定义 - 避免循环导入"""

from dataclasses import dataclass, field
from typing import Self


@dataclass(slots=True, kw_only=True)
class ScientificTemplateProduct:
    """科学模板产品数据模型"""

    # 基本信息和价格
    parent: str = ""
    title: str = ""
    list_price: str = ""
    list_price_gp: str = ""
    base_price: str = ""
    base_price_gp: str = ""
    supplier_list_price: str = ""
    cost_price: str = ""

    # 供应商和物流
    supplier: str = ""
    currency: str = ""
    shipping: str = ""

    # 分类和名称
    product_groups: str = ""
    additional_names: str = ""

    # 应用和技术细节
    applications: str = ""
    buffer: str = ""
    blocking_peptide: str = ""
    cas_number: str = ""
    ce_ivd: str = ""
    conjugate: str = ""
    source: str = ""

    # 宿主和克隆信息
    host: str = ""
    clone: str = ""
    clonality: str = ""
    isotype: str = ""
    immunogens: str = ""

    # 物种反应性
    species_reactivity: str = ""
    reactivities: str = ""
    species: str = ""

    # 产品和文档
    concentration: str = ""
    datasheet_url: str = ""
    image_urls: str = ""
    image_description1: str = ""
    image_url1: str = ""
    image_description2: str = ""
    image_url2: str = ""
    image_description3: str = ""
    image_url3: str = ""
    image_description4: str = ""
    image_url4: str = ""
    image_description5: str = ""
    image_url5: str = ""

    # 产品详情
    extra_details: str = ""
    format: str = ""
    formulation: str = ""
    gene_details: str = ""
    molecular_weight: str = ""
    physical_state: str = ""
    protein_details: str = ""
    control: str = ""
    purity: str = ""
    purification: str = ""
    references: str = ""
    research_area: str = ""
    sequence: str = ""
    solid_percentage: str = ""
    specificity: str = ""
    range: str = ""
    sensitivity: str = ""
    type: str = ""
    storage_conditions: str = ""

    # 标记和修饰
    nucleobase: str = ""
    sugar: str = ""
    phosphate: str = ""
    epigenetic_modification: str = ""
    label_position: str = ""
    emission_range: str = ""
    dna_labeling_method: str = ""
    rna_labeling_method: str = ""
    reference_available: str = ""

    # 价格和优先级
    is_academic_price: str = ""
    priority: str = ""
    keywords: str = ""

    # 相关产品
    related_product1: str = ""
    related_product2: str = ""
    related_product3: str = ""
    related_product4: str = ""
    related_product5: str = ""

    # 品牌和内容
    brand: str = ""
    content1_title: str = ""
    content1: str = ""
    content2_title: str = ""
    content2: str = ""
    content3_title: str = ""
    content3: str = ""
    content4_title: str = ""
    content4: str = ""
    content5_title: str = ""
    content5: str = ""

    # 完整信息
    applications_full: str = ""
    host_full: str = ""
    reactivities_full: str = ""
    ptm: str = ""
    preservative: str = ""
    epitope_tag: str = ""
    long_description: str = ""

    # 基因和数据库
    gene_symbol: str = ""
    uniprot: str = ""
    accession: str = ""
    synonyms: str = ""

    # 认证和编码
    eu_certification: str = ""
    commodity_code: str = ""
    amino_acid_details: str = ""
    delta_detail: str = ""

    def __post_init__(self):
        """验证必填字段"""
        if not self.parent or not self.parent.strip():
            raise ValueError("必填字段 'parent' 不能为空")
        if not self.title or not self.title.strip():
            raise ValueError("必填字段 'title' 不能为空")


@dataclass(slots=True, kw_only=True)
class Size:
    size: str = ""
    list_price: str = ""
    discount: str = ""
    transfer_price: str = ""

    def __post_init__(self):
        """验证必填字段"""
        if not self.size or not self.size.strip():
            raise ValueError("必填字段 'size' 不能为空")
        if not self.list_price or not self.list_price.strip():
            raise ValueError("必填字段 'list_price' 不能为空")

    @staticmethod
    def clean_price(price_data: str) -> str:
        """
        清理价格字符串中的货币符号
        
        Args:
            price_data: 原始价格字符串
        
        Returns:
            清理后的价格字符串
        """
        if not price_data:
            return ""
        return price_data.strip("$€£¥ ")

    @classmethod
    def from_product_data(
            cls,
            *,
            size: str,
            list_price: str,
            discount: str | None = None,
            transfer_price: str | None = None,
    ) -> Self:
        """
        从产品数据创建 Size 对象
        
        Args:
            size: 规格大小（必填）
            list_price: 标价（必填，必须可转为浮点数）
            discount: 折扣率（可选）
            transfer_price: 转移价格（可选）
        
        Returns:
            Size 对象
        
        Raises:
            ValueError: 当 size 为空、list_price 为空或无法转换为浮点数时
        """
        # 验证必填字段
        if not size or not size.strip():
            raise ValueError("必填字段 'size' 不能为空")
        if not list_price or not list_price.strip():
            raise ValueError("必填字段 'list_price' 不能为空")

        # 转换 list_price 为浮点数
        try:
            cleaned_price = Size.clean_price(list_price)
            list_price_val = float(cleaned_price)
        except (ValueError, TypeError):
            raise ValueError(f"list_price '{list_price}' 无法转换为浮点数")

        # 转换 discount 和 transfer_price（如果提供）
        discount_val = None
        transfer_price_val = None

        if discount is not None and discount.strip():
            try:
                discount_val = float(discount)
            except (ValueError, TypeError):
                discount_val = None

        if transfer_price is not None and transfer_price.strip():
            try:
                cleaned_transfer = Size.clean_price(transfer_price)
                transfer_price_val = float(cleaned_transfer)
            except (ValueError, TypeError):
                transfer_price_val = None

        # 计算逻辑：优先使用 transfer_price，其次使用 discount
        final_discount = None
        final_transfer_price = None

        if transfer_price_val is not None:
            # 有 transfer_price，优先使用
            final_transfer_price = transfer_price_val
            # 如果有 discount 也保留，否则根据 transfer_price 计算
            if discount_val is not None:
                final_discount = discount_val
            else:
                final_discount = round(1 - (transfer_price_val / list_price_val), 2) if list_price_val > 0 else 0
        elif discount_val is not None:
            # 只有 discount，用它计算 transfer_price
            final_discount = discount_val
            final_transfer_price = list_price_val * (1 - discount_val)
        else:
            # 两者都没有，默认为 0
            final_discount = 0
            final_transfer_price = list_price_val

        return cls(
            size=size.strip(),
            list_price=str(list_price_val),
            discount=str(final_discount),
            transfer_price=str(round(final_transfer_price, 2)),
        )


@dataclass(slots=True, kw_only=True)
class ScientificSize:
    parent_sk_number: str = ""
    supplier: str = ""
    size: list[Size] = field(default_factory=list)
