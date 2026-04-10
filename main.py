import csv
import os
from dataclasses import dataclass, asdict, field
from pathlib import Path

import pandas as pd
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from tqdm import tqdm

root_path = os.path.dirname(os.path.abspath(__file__))
IMPORT_PATH = os.path.join(root_path, "import")
EXPORT_PATH = os.path.join(root_path, "export")


def safe_str(value) -> str:
    """安全转换，将NaN转换为空字符串"""
    if pd.isna(value):
        return ""
    result = str(value).strip()
    # 清理特殊标记
    if result.upper() in ("INQUIRE", "INQUIRY", "N/A", "NULL", "NONE"):
        return ""
    return result


def clean_excel_string(value: str) -> str:
    """使用openpyxl的正则表达式清理Excel非法字符"""
    if not value:
        return value
    return ILLEGAL_CHARACTERS_RE.sub('', value)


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
    size: list[Size] = field(default_factory=Size)


def map_csv_to_product(row: pd.Series) -> ScientificTemplateProduct:
    """将CSV行数据映射到ScientificTemplateProduct"""
    return ScientificTemplateProduct(
        # 基本信息
        parent=safe_str(row.get('catalog_number', '')),
        title=safe_str(row.get('products_full_name', '')),

        # 供应商和物流
        supplier="MBS",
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
        # 其他字段保持默认空值
    )


"""
    折扣规则：
    - 价格 <= $2499: 折扣 15%
    - 价格 $2500-$4999: 折扣 10%
    - 价格 >= $5000: 折扣 5%
"""


def get_discount(list_price_str: str) -> str:
    """根据价格计算折扣率"""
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


def calculate_transfer_price(list_price_str: str, discount_str: str) -> str:
    """计算转移价格：transfer_price = list_price * (1 - discount)"""
    try:
        list_price = float(list_price_str)
        discount = float(discount_str)
        transfer_price = list_price * (1 - discount)
        return str(round(transfer_price, 2))
    except (ValueError, TypeError):
        return ""


def get_sizes(row: pd.Series):
    """生成器：从行数据中提取所有有效的Size对象"""

    products_type = safe_str(row.get(f'products_type', ''))
    additional_discount = "0.00"
    for i in range(1, 21):
        size_val = safe_str(row.get(f'size{i}', ''))

        if "5x" in size_val[:3] or "10x" in size_val[:3] and "ELISA" in products_type.upper():  # 跳过5x和10x的size
            additional_discount = "0.05"
        if not size_val:  # 跳过空的size
            continue

        list_price_str = safe_str(row.get(f'price{i}', ''))
        if not list_price_str:  # 跳过没有价格的size
            continue

        discount = get_discount(list_price_str)

        discount = str(round(float(discount) + float(additional_discount), 2))

        # 尝试从CSV读取transfer_price，如果为空则自动计算
        transfer_price_str = safe_str(row.get(f'transfer_price{i}', ''))
        if not transfer_price_str:
            transfer_price_str = calculate_transfer_price(list_price_str, discount)

        yield Size(
            size=size_val,
            list_price=list_price_str,
            discount=discount,
            transfer_price=transfer_price_str
        )


def map_csv_to_size(row: pd.Series) -> ScientificSize:
    """将CSV行数据映射到ScientificSize，使用自动计算的折扣"""
    return ScientificSize(
        parent_sk_number=safe_str(row.get('catalog_number', '')),
        supplier="MBS",
        size=list(get_sizes(row))  # 使用生成器获取所有有效的Size
    )


def read_csv_files(import_path: str) -> tuple[list[ScientificTemplateProduct], list[ScientificSize]]:
    """按顺序读取import文件夹中的所有CSV文件"""
    products = []
    sizes = []

    csv_files = sorted(Path(import_path).glob('*.csv'))

    if not csv_files:
        print("⚠ 警告: import文件夹中没有找到CSV文件")
        return products, sizes

    print(f"\n📁 找到 {len(csv_files)} 个CSV文件\n")

    # 先统计总行数
    total_rows = 0
    for csv_file in csv_files:
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)  # 跳过表头
            total_rows += sum(1 for _ in reader)

    print(f"📊 总计需要处理: {total_rows} 行数据\n")

    # 使用tqdm显示进度
    with tqdm(total=total_rows, desc="处理进度", unit="行") as pbar:
        for idx, csv_file in enumerate(csv_files, 1):
            print(f"[{idx}/{len(csv_files)}] 正在读取: {csv_file.name}")
            try:
                # 以纯文本方式读取CSV
                with open(csv_file, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)

                row_count = len(rows)
                print(f"  ✓ 读取到 {row_count} 行数据")

                for row in rows:
                    # 将dict转换为Series以便兼容原有逻辑
                    row_series = pd.Series(row)
                    product = map_csv_to_product(row_series)
                    size = map_csv_to_size(row_series)
                    products.append(product)
                    sizes.append(size)
                    pbar.update(1)

                print(f"  ✓ 成功映射 {row_count} 条数据\n")

            except Exception as e:
                print(f"  ✗ 错误: {str(e)}\n")

    print(f"\n📊 总计: {len(products)} 条产品数据, {len(sizes)} 条规格数据\n")
    return products, sizes


def write_csv_split(products: list[ScientificTemplateProduct], export_path: str, max_rows_per_file: int = 500000):
    """将产品数据分割写入多个CSV文件（流式处理，低内存）"""
    os.makedirs(export_path, exist_ok=True)

    if not products:
        print("⚠ 没有产品数据可导出")
        return

    total_files = (len(products) + max_rows_per_file - 1) // max_rows_per_file

    print(f"\n{'=' * 60}")
    print(f"📝 开始导出产品数据（CSV格式）")
    print(f"   总数据量: {len(products)} 行")
    print(f"   每文件最大: {max_rows_per_file} 行")
    print(f"   将生成: {total_files} 个文件")
    print(f"{'=' * 60}\n")

    general_header_mapping = {
        'parent': 'Parent',
        'title': 'Title',
        'list_price': 'ListPrice',
        'list_price_gp': 'ListPriceGp',
        'base_price': 'BasePrice',
        'base_price_gp': 'BasePriceGp',
        'supplier_list_price': 'SupplierListPrice',
        'cost_price': 'CostPrice',
        'supplier': 'Supplier',
        'currency': 'Currency',
        'shipping': 'Shipping',
        'product_groups': 'ProductGroups',
        'additional_names': 'AdditionalNames',
        'applications': 'Applications',
        'buffer': 'Buffer',
        'blocking_peptide': 'BlockingPeptide',
        'cas_number': 'CASNumber',
        'ce_ivd': 'CEIVD',
        'conjugate': 'Conjugate',
        'source': 'Source',
        'host': 'Host',
        'clone': 'Clone',
        'clonality': 'Clonality',
        'isotype': 'Isotype',
        'immunogens': 'Immunogens',
        'species_reactivity': 'SpeciesReactivity',
        'reactivities': 'Reactivities',
        'species': 'Species',
        'concentration': 'Concentration',
        'datasheet_url': 'DatasheetUrl',
        'image_urls': 'ImageUrls',
        'image_description1': 'ImageDescription1',
        'image_url1': 'ImageUrl1',
        'image_description2': 'ImageDescription2',
        'image_url2': 'ImageUrl2',
        'image_description3': 'ImageDescription3',
        'image_url3': 'ImageUrl3',
        'image_description4': 'ImageDescription4',
        'image_url4': 'ImageUrl4',
        'image_description5': 'ImageDescription5',
        'image_url5': 'ImageUrl5',
        'extra_details': 'ExtraDetails',
        'format': 'Format',
        'formulation': 'Formulation',
        'gene_details': 'GeneDetails',
        'molecular_weight': 'MolecularWeight',
        'physical_state': 'PhysicalState',
        'protein_details': 'ProteinDetails',
        'control': 'Control',
        'purity': 'Purity',
        'purification': 'Purification',
        'references': 'References',
        'research_area': 'ResearchArea',
        'sequence': 'Sequence',
        'solid_percentage': 'SolidPercentage',
        'specificity': 'Specificity',
        'range': 'Range',
        'sensitivity': 'Sensitivity',
        'type': 'Type',
        'storage_conditions': 'StorageConditions',
        'nucleobase': 'Nucleobase',
        'sugar': 'Sugar',
        'phosphate': 'Phosphate',
        'epigenetic_modification': 'EpigeneticModification',
        'label_position': 'LabelPosition',
        'emission_range': 'EmissionRange',
        'dna_labeling_method': 'DNALabelingMethod',
        'rna_labeling_method': 'RNALabelingMethod',
        'reference_available': 'ReferenceAvailable',
        'is_academic_price': 'IsAcademicPrice',
        'priority': 'Priority',
        'keywords': 'Keywords',
        'related_product1': 'RelatedProduct1',
        'related_product2': 'RelatedProduct2',
        'related_product3': 'RelatedProduct3',
        'related_product4': 'RelatedProduct4',
        'related_product5': 'RelatedProduct5',
        'brand': 'Brand',
        'content1_title': 'Content1Title',
        'content1': 'Content1',
        'content2_title': 'Content2Title',
        'content2': 'Content2',
        'content3_title': 'Content3Title',
        'content3': 'Content3',
        'content4_title': 'Content4Title',
        'content4': 'Content4',
        'content5_title': 'Content5Title',
        'content5': 'Content5',
        'applications_full': 'ApplicationsFull',
        'host_full': 'HostFull',
        'reactivities_full': 'ReactivitiesFull',
        'ptm': 'PTM',
        'preservative': 'Preservative',
        'epitope_tag': 'EpitopeTag',
        'long_description': 'LongDescription',
        'gene_symbol': 'GeneSymbol',
        'uniprot': 'Uniprot',
        'accession': 'Accession',
        'synonyms': 'Synonyms',
        'eu_certification': 'EU Certification',
        'commodity_code': 'Commodity Code',
        'amino_acid_details': 'Amino Acid Details',
        'delta_detail': 'Delta Detail'
    }

    fieldnames = list(ScientificTemplateProduct.__dataclass_fields__.keys())
    display_headers = [general_header_mapping.get(field, field) for field in fieldnames]

    with tqdm(total=len(products), desc="导出产品", unit="行") as pbar:
        for file_idx in range(total_files):
            start_idx = file_idx * max_rows_per_file
            end_idx = min(start_idx + max_rows_per_file, len(products))
            chunk = products[start_idx:end_idx]

            output_file = os.path.join(export_path, f'{chunk[0].supplier}_{file_idx + 1}.csv')

            # 使用csv.writer流式写入，低内存占用
            with open(output_file, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(display_headers)

                for product in chunk:
                    product_dict = asdict(product)
                    row_data = [clean_excel_string(str(product_dict.get(field, ''))) for field in fieldnames]
                    writer.writerow(row_data)
                    pbar.update(1)

            print(f"  ✓ [{file_idx + 1}/{total_files}] {output_file} ({len(chunk)} 行)")

    print(f"\n✓ 产品数据导出完成！共 {total_files} 个文件\n")


def write_size_csv_split(sizes: list[ScientificSize], export_path: str, max_rows_per_file: int = 500000):
    """将规格数据展开并分割写入多个CSV文件（流式处理，低内存）"""
    os.makedirs(export_path, exist_ok=True)

    if not sizes:
        print("⚠ 没有规格数据可导出")
        return

    # 先统计展开后的总行数
    total_expanded = 0
    for size_data in sizes:
        size_dict = asdict(size_data)
        if isinstance(size_dict['size'], list):
            total_expanded += sum(1 for s in size_dict['size'] if s['size'])

    if total_expanded == 0:
        print("⚠ 没有有效的规格数据可导出")
        return

    total_files = (total_expanded + max_rows_per_file - 1) // max_rows_per_file

    print(f"\n{'=' * 60}")
    print(f"📝 开始导出规格数据（CSV格式）")
    print(f"   总数据量: {total_expanded} 行")
    print(f"   每文件最大: {max_rows_per_file} 行")
    print(f"   将生成: {total_files} 个文件")
    print(f"{'=' * 60}\n")

    # 按用户指定的字段顺序
    fieldnames = [
        'ParentSkuNumber', 'Supplier', 'SkuNumber', 'Name', 'Price',
        'BasePrice', 'CostPrice', 'SupplierListPrice', 'BasePriceGp',
        'ListPriceGp', 'CostPriceGmbH', 'SupplierListPriceGmbH',
        'CurrencyGmbH', 'ImmediateDispatch', 'SC:supplierSku',
        'SC:supplierParent', 'SC:supplierSize', 'distributor:Match',
        'distributor:Candidates', 'distributor:ArtNo', 'distributor:Type',
        'distributor:Shipping', 'distributor:Storage',
        'distributor:SupplierList', 'distributor:UID'
    ]

    # 使用生成器流式展开数据，避免一次性加载所有展开数据到内存
    def generate_expanded_sizes():
        for size_data in sizes:
            size_dict = asdict(size_data)
            if isinstance(size_dict['size'], list):
                for s in size_dict['size']:
                    if s['size']:  # 只添加非空的size
                        yield {
                            'ParentSkuNumber': size_dict['parent_sk_number'],
                            'Supplier': size_dict['supplier'],
                            'SkuNumber': s['size'],
                            'Name': '',
                            'Price': '',
                            'BasePrice': '',
                            'CostPrice': s['transfer_price'],
                            'SupplierListPrice': s['list_price'],
                            'BasePriceGp': '',
                            'ListPriceGp': '',
                            'CostPriceGmbH': '',
                            'SupplierListPriceGmbH': '',
                            'CurrencyGmbH': '',
                            'ImmediateDispatch': '',
                            'SC:supplierSku': '',
                            'SC:supplierParent': '',
                            'SC:supplierSize': s['size'],
                            'distributor:Match': '',
                            'distributor:Candidates': '',
                            'distributor:ArtNo': '',
                            'distributor:Type': '',
                            'distributor:Shipping': '',
                            'distributor:Storage': '',
                            'distributor:SupplierList': s['transfer_price'],
                            'distributor:UID': ''
                        }

    expanded_generator = generate_expanded_sizes()

    with tqdm(total=total_expanded, desc="导出规格", unit="行") as pbar:
        for file_idx in range(total_files):
            output_file = os.path.join(export_path, f'MBS_Size_{file_idx + 1}.csv')

            # 使用csv.writer流式写入
            with open(output_file, 'w', encoding='utf-8-sig', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(fieldnames)

                # 分批写入当前文件的数据
                rows_written = 0
                try:
                    while rows_written < max_rows_per_file:
                        size_row = next(expanded_generator)
                        row_data = [clean_excel_string(str(size_row.get(field, ''))) for field in fieldnames]
                        writer.writerow(row_data)
                        pbar.update(1)
                        rows_written += 1
                except StopIteration:
                    # 数据已全部读取完毕
                    pass

            print(f"  ✓ [{file_idx + 1}/{total_files}] {output_file} ({rows_written} 行)")

            # 如果已经写完所有数据，提前退出
            if rows_written < max_rows_per_file:
                break

    print(f"\n✓ 规格数据导出完成！共 {file_idx + 1} 个文件\n")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("  Scientific Template Product 数据处理工具")
    print("=" * 60)

    # 读取CSV文件
    products, sizes = read_csv_files(IMPORT_PATH)

    if not products and not sizes:
        print("\n⚠ 没有数据可导出\n")
        return

    # 写入产品CSV文件
    if products:
        write_csv_split(products, EXPORT_PATH, max_rows_per_file=1000000)

    # 写入规格CSV文件
    if sizes:
        write_size_csv_split(sizes, EXPORT_PATH, max_rows_per_file=1000000)

    print("\n" + "=" * 60)
    print("  ✨ 处理完成!")
    print("=" * 60 + "\n")


if __name__ == '__main__':
    main()
