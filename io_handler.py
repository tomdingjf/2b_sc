"""CSV文件读写模块"""

import csv
import os
from pathlib import Path
from typing import Tuple
from dataclasses import asdict

import pandas as pd
from tqdm import tqdm

from models import ScientificTemplateProduct, ScientificSize
from utils import clean_excel_string
from suppliers.base import SupplierRegistry
from logger import logger
from timer import timer


def read_csv_files(import_path: str, supplier_name: str = None) -> Tuple[list[ScientificTemplateProduct], list[ScientificSize]]:
    """
    按顺序读取import文件夹中的所有CSV文件，使用指定或自动检测的供应商解析器
    
    Args:
        import_path: CSV文件目录路径
        supplier_name: 供应商名称，None则自动检测
    
    Returns:
        (产品列表, 规格列表) 元组
    """
    logger.info("=" * 60)
    logger.info("开始读取CSV文件")
    logger.info(f"输入目录: {import_path}")
    
    products = []
    sizes = []

    csv_files = sorted(Path(import_path).glob('*.csv'))

    if not csv_files:
        logger.warning("⚠ import文件夹中没有找到CSV文件")
        print("⚠ 警告: import文件夹中没有找到CSV文件")
        return products, sizes

    # 确定使用的解析器
    if supplier_name:
        parser = SupplierRegistry.get_parser(supplier_name)
        if not parser:
            available = SupplierRegistry.list_suppliers()
            error_msg = f"✗ 未找到供应商 '{supplier_name}'，可用: {', '.join(available)}"
            logger.error(error_msg)
            print(f"✗ 错误: 未找到供应商 '{supplier_name}'")
            print(f"  可用的供应商: {', '.join(available)}")
            return products, sizes
        logger.info(f"✓ 使用指定的供应商解析器: {parser.supplier_name}")
        print(f"✓ 使用指定的供应商解析器: {parser.supplier_name}")
    else:
        # 自动检测：根据第一个文件确定解析器
        first_file = csv_files[0].name
        parser = SupplierRegistry.auto_detect(first_file)
        if not parser:
            available = SupplierRegistry.list_suppliers()
            error_msg = f"✗ 无法自动检测供应商，文件: {first_file}，可用: {', '.join(available)}"
            logger.error(error_msg)
            print(f"✗ 错误: 无法自动检测供应商，文件: {first_file}")
            print(f"  可用的供应商: {', '.join(available)}")
            return products, sizes
        logger.info(f"✓ 自动检测到供应商: {parser.supplier_name} (匹配模式: {parser.file_pattern})")
        print(f"✓ 自动检测到供应商: {parser.supplier_name} (匹配模式: {parser.file_pattern})")

    logger.info(f"找到 {len(csv_files)} 个CSV文件")
    print(f"\n📁 找到 {len(csv_files)} 个CSV文件\n")

    # 先统计总行数
    total_rows = 0
    for csv_file in csv_files:
        with open(csv_file, 'r', encoding='utf-8-sig') as f:
            reader = csv.reader(f)
            next(reader)  # 跳过表头
            total_rows += sum(1 for _ in reader)

    logger.info(f"总计需要处理: {total_rows} 行数据")
    print(f"📊 总计需要处理: {total_rows} 行数据\n")

    # 开始计时
    timer.start("read_csv")

    # 使用tqdm显示进度
    with tqdm(total=total_rows, desc="处理进度", unit="行") as pbar:
        for idx, csv_file in enumerate(csv_files, 1):
            logger.debug(f"正在读取: {csv_file.name}")
            print(f"[{idx}/{len(csv_files)}] 正在读取: {csv_file.name}")
            try:
                # 以纯文本方式读取CSV
                with open(csv_file, 'r', encoding='utf-8-sig') as f:
                    reader = csv.DictReader(f)
                    rows = list(reader)

                row_count = len(rows)
                logger.debug(f"读取到 {row_count} 行数据")
                print(f"  ✓ 读取到 {row_count} 行数据")

                for row in rows:
                    # 将dict转换为Series以便兼容原有逻辑
                    row_series = pd.Series(row)
                    
                    # 验证数据行
                    if not parser.validate_row(row_series):
                        pbar.update(1)
                        continue
                    
                    # 使用供应商解析器进行映射
                    product = parser.parse_product(row_series)
                    size_list = parser.parse_sizes(row_series)
                    
                    products.append(product)
                    
                    # 创建规格对象
                    if size_list:
                        size_obj = ScientificSize(
                            parent_sk_number=product.parent,
                            supplier=parser.supplier_name,
                            size=size_list
                        )
                        sizes.append(size_obj)
                    
                    pbar.update(1)

                logger.debug(f"成功映射 {row_count} 条数据")
                print(f"  ✓ 成功映射 {row_count} 条数据\n")

            except Exception as e:
                logger.error(f"处理文件 {csv_file.name} 时出错: {str(e)}", exc_info=True)
                print(f"  ✗ 错误: {str(e)}\n")

    # 停止计时
    elapsed = timer.stop("read_csv")
    
    logger.info(f"CSV读取完成 - 产品: {len(products)}, 规格: {len(sizes)}, 耗时: {timer.format_elapsed('read_csv')}")
    print(f"\n📊 总计: {len(products)} 条产品数据, {len(sizes)} 条规格数据")
    print(f"⏱️  读取耗时: {timer.format_elapsed('read_csv')}\n")
    
    return products, sizes


def write_products_csv(products: list[ScientificTemplateProduct], export_path: str, max_rows_per_file: int = 1000000):
    """
    将产品数据分割写入多个CSV文件（流式处理，低内存）
    
    Args:
        products: 产品数据列表
        export_path: 导出目录路径
        max_rows_per_file: 单个文件最大行数
    """
    logger.info("开始导出产品数据")
    timer.start("export_products")
    
    os.makedirs(export_path, exist_ok=True)

    if not products:
        logger.warning("⚠ 没有产品数据可导出")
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

    # 停止计时
    timer.stop("export_products")
    logger.info(f"产品数据导出完成 - 共 {total_files} 个文件, 耗时: {timer.format_elapsed('export_products')}")
    print(f"\n✓ 产品数据导出完成！共 {total_files} 个文件")
    print(f"⏱️  导出耗时: {timer.format_elapsed('export_products')}\n")


def write_sizes_csv(sizes: list[ScientificSize], export_path: str, max_rows_per_file: int = 1000000):
    """
    将规格数据展开并分割写入多个CSV文件（流式处理，低内存）
    
    Args:
        sizes: 规格数据列表
        export_path: 导出目录路径
        max_rows_per_file: 单个文件最大行数
    """
    logger.info("开始导出规格数据")
    timer.start("export_sizes")
    
    os.makedirs(export_path, exist_ok=True)

    if not sizes:
        logger.warning("⚠ 没有规格数据可导出")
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
        last_file_idx = 0
        for file_idx in range(total_files):
            output_file = os.path.join(export_path, f'{sizes[0].supplier}_Size_{file_idx + 1}.csv')
            last_file_idx = file_idx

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

    # 停止计时
    timer.stop("export_sizes")
    logger.info(f"规格数据导出完成 - 共 {last_file_idx + 1} 个文件, 耗时: {timer.format_elapsed('export_sizes')}")
    print(f"\n✓ 规格数据导出完成！共 {last_file_idx + 1} 个文件")
    print(f"⏱️  导出耗时: {timer.format_elapsed('export_sizes')}\n")
