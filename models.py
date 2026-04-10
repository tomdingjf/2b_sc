"""数据模型定义 - 避免循环导入"""

from dataclasses import dataclass, field


@dataclass(slots=True, kw_only=True)
class ScientificTemplateProduct:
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


@dataclass(slots=True, kw_only=True)
class Size:
    size: str = ""
    list_price: str = ""
    discount: str = ""
    transfer_price: str = ""


@dataclass(slots=True, kw_only=True)
class ScientificSize:
    parent_sk_number: str = ""
    supplier: str = ""
    size: list[Size] = field(default_factory=list)
