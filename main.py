"""
Scientific Template Product 数据处理工具

一个支持多供应商的插件化数据转换系统，
用于将供应商CSV数据转换为电商平台标准格式。
"""

import sys
import os

# 导入IO处理模块
from io_handler import read_csv_files, write_products_csv, write_sizes_csv
from suppliers.base import SupplierRegistry
from logger import logger
from timer import timer

# 路径配置
root_path = os.path.dirname(os.path.abspath(__file__))
IMPORT_PATH = os.path.join(root_path, "import")
EXPORT_PATH = os.path.join(root_path, "export")


def main(supplier_name: str = None):
    """
    主函数 - 数据处理流程编排
    
    Args:
        supplier_name: 指定供应商名称，None则自动检测
    """
    # 开始总计时
    timer.start("total_processing")
    
    logger.info("=" * 60)
    logger.info("Scientific Template Product 数据处理工具启动")
    print("\n" + "=" * 60)
    print("  Scientific Template Product 数据处理工具")
    print("=" * 60)
    
    # 显示可用的供应商
    available_suppliers = SupplierRegistry.list_suppliers()
    if available_suppliers:
        logger.info(f"已加载的供应商: {', '.join(available_suppliers)}")
        print(f"\n📦 已加载的供应商: {', '.join(available_suppliers)}")
    else:
        logger.warning("⚠ 没有可用的供应商解析器")
        print("\n⚠ 警告: 没有可用的供应商解析器")
        return

    # 读取CSV文件
    products, sizes = read_csv_files(IMPORT_PATH, supplier_name)

    if not products and not sizes:
        logger.warning("⚠ 没有数据可导出")
        print("\n⚠ 没有数据可导出\n")
        return

    # 写入产品CSV文件
    if products:
        write_products_csv(products, EXPORT_PATH, max_rows_per_file=1000000)

    # 写入规格CSV文件
    if sizes:
        write_sizes_csv(sizes, EXPORT_PATH, max_rows_per_file=1000000)

    # 停止总计时
    timer.stop("total_processing")
    
    # 显示总体统计
    logger.info("=" * 60)
    logger.info("处理完成总结")
    logger.info(f"总耗时: {timer.format_elapsed('total_processing')}")
    
    print("\n" + "=" * 60)
    print("  ✨ 处理完成!")
    print(f"  ⏱️  总耗时: {timer.format_elapsed('total_processing')}")
    print("=" * 60 + "\n")


if __name__ == '__main__':
    # 支持命令行参数指定供应商
    supplier = None
    if len(sys.argv) > 1:
        supplier = sys.argv[1]
        print(f"📌 命令行指定供应商: {supplier}\n")
    
    main(supplier)
