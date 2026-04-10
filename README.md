# Scientific Template Product 数据处理工具

一个支持多供应商的**插件化数据转换系统**，用于将不同供应商的CSV产品数据转换为电商平台标准格式。

## ✨ 特性

- 🎯 **插件化架构** - 轻松添加新供应商，无需修改核心代码
- 🚀 **高性能处理** - 流式读写，支持百万级数据量
- 🔧 **自动检测** - 根据文件名自动匹配供应商解析器
- 📊 **进度可视化** - 实时显示处理进度和统计信息
- 💾 **内存优化** - 分批处理，低内存占用
- 🛡️ **数据清洗** - 自动处理空值、特殊字符和Excel非法字符

## 📁 项目结构

```
2b_scientific/
├── main.py                 # 程序入口（流程编排）
├── models.py               # 数据模型定义
├── utils.py                # 通用工具函数
├── io_handler.py           # CSV文件读写处理
├── pyproject.toml          # 项目配置和依赖
├── suppliers/              # 供应商插件目录 ⭐
│   ├── __init__.py        # 自动注册机制
│   ├── base.py            # 基类和注册中心
│   ├── mbs.py             # MyBioSource供应商实现
│   └── _template.py       # 新供应商模板
├── import/                 # CSV输入目录
└── export/                 # CSV输出目录
```

## 🚀 快速开始

### 1. 环境准备

```bash
# 安装 uv（如果还没有）
pip install uv

# 安装依赖
uv sync
```

### 2. 准备数据

将供应商CSV文件放入 `import/` 目录：

```bash
import/
├── MBS1.csv
└── MBS2.csv
```

### 3. 运行程序

**方式一：自动检测供应商（推荐）**
```bash
python main.py
```

**方式二：指定供应商**
```bash
python main.py MBS
```

### 4. 查看结果

处理完成后，在 `export/` 目录查看输出文件：

```bash
export/
├── MBS_1.csv          # 产品数据
└── MBS_Size_1.csv     # 规格数据
```

## 🔧 添加新供应商

只需 **3步** 即可支持新供应商：

### 步骤1: 复制模板

```bash
cp suppliers/_template.py suppliers/your_supplier.py
```

### 步骤2: 编辑文件

修改 `suppliers/your_supplier.py`，实现以下方法：

```python
class YourSupplierParser(BaseSupplierParser):
    @property
    def supplier_name(self) -> str:
        return "YOUR_NAME"  # 唯一标识
    
    @property
    def file_pattern(self) -> str:
        return "YOUR*.csv"  # 文件匹配模式
    
    def parse_product(self, row: pd.Series) -> ScientificTemplateProduct:
        # 将CSV字段映射到标准产品对象
        return ScientificTemplateProduct(
            parent=safe_str(row.get('product_id', '')),
            title=safe_str(row.get('product_name', '')),
            # ... 其他字段
        )
    
    def get_discount(self, list_price_str: str) -> str:
        # 实现折扣规则
        return "0.15"
    
    def parse_sizes(self, row: pd.Series) -> list[Size]:
        # 提取规格信息
        sizes = []
        # ... 你的逻辑
        return sizes
```

### 步骤3: 测试运行

```bash
python main.py YOUR_NAME
```

**无需修改任何核心代码！** 系统会自动发现并注册新供应商。

## 📋 核心模块说明

### 数据模型 (models.py)

- `ScientificTemplateProduct` - 产品信息（167个字段）
- `ScientificSize` - 规格信息
- `Size` - 单个规格详情

### 工具函数 (utils.py)

- `safe_str()` - 安全字符串转换，处理NaN和特殊标记
- `clean_excel_string()` - 清理Excel非法字符

### IO处理 (io_handler.py)

- `read_csv_files()` - 读取并解析CSV文件
- `write_products_csv()` - 导出产品数据
- `write_sizes_csv()` - 导出规格数据

### 供应商插件 (suppliers/)

- `BaseSupplierParser` - 所有供应商必须实现的基类
- `SupplierRegistry` - 供应商注册中心和管理器

## 💡 MBS供应商示例

MyBioSource (MBS) 供应商实现了完整的业务逻辑：

**折扣规则：**
- ≤$2,499 → 15% 折扣
- $2,500-$4,999 → 10% 折扣
- ≥$5,000 → 5% 折扣
- ELISA产品 5x/10x包装 → 额外+5%

**数据映射：**
- catalog_number → Parent
- products_full_name → Title
- host → HostFull
- reactivity → ReactivitiesFull
- 等等...

查看 [suppliers/mbs.py](suppliers/mbs.py) 了解完整实现。

## ⚙️ 配置说明

### 路径配置

在 `main.py` 中修改：

```python
IMPORT_PATH = os.path.join(root_path, "import")  # 输入目录
EXPORT_PATH = os.path.join(root_path, "export")  # 输出目录
```

### 分片大小

调整单文件最大行数：

```python
write_products_csv(products, EXPORT_PATH, max_rows_per_file=500000)
write_sizes_csv(sizes, EXPORT_PATH, max_rows_per_file=500000)
```

## 🐛 常见问题

**Q: 如何查看已注册的供应商？**
```python
from suppliers.base import SupplierRegistry
print(SupplierRegistry.list_suppliers())
```

**Q: 如何处理同一供应商多种文件格式？**
A: 创建多个解析器类，使用不同的 `file_pattern`。

**Q: 数据验证失败怎么办？**
A: 实现 `validate_row()` 方法，返回 False 跳过无效行。

**Q: 性能如何优化？**
A: 系统已采用流式处理和生成器，通常无需额外优化。大数据量时可调整 `max_rows_per_file`。

## 📊 性能指标

- 处理速度: ~3000 行/秒
- 内存占用: < 500MB（百万级数据）
- 支持文件大小: 无限制（自动分片）

## 🛠️ 技术栈

- **Python**: >=3.12
- **pandas**: 数据处理
- **openpyxl**: Excel字符清理
- **tqdm**: 进度条显示

## 📝 开发指南

### 代码规范

1. 每个供应商一个独立文件
2. 实现所有必需的抽象方法
3. 使用 `safe_str()` 处理空值
4. 添加详细的文档字符串
5. 遵循PEP 8编码规范

### 调试技巧

```python
# 测试单个解析器
from suppliers.mbs import MBSSupplierParser
import pandas as pd

parser = MBSSupplierParser()
test_row = pd.Series({'catalog_number': 'TEST001'})
product = parser.parse_product(test_row)
print(product)
```

## 🤝 贡献

欢迎提交新的供应商解析器！请确保：

1. ✅ 继承 `BaseSupplierParser` 基类
2. ✅ 实现所有必需方法
3. ✅ 添加完整的文档注释
4. ✅ 测试通过各种边界情况

## 📄 许可证

本项目仅供内部使用。

---

**需要帮助？** 查看 `suppliers/_template.py` 或联系开发团队。