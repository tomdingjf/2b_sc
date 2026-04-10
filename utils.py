"""通用工具函数"""

import pandas as pd
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE


def safe_str(value) -> str:
    """
    安全转换，将NaN转换为空字符串
    
    Args:
        value: 任意类型的值
    
    Returns:
        清理后的字符串
    """
    if pd.isna(value):
        return ""
    result = str(value).strip()
    # 清理特殊标记
    if result.upper() in ("INQUIRE", "INQUIRY", "N/A", "NULL", "NONE"):
        return ""
    return result


def clean_excel_string(value: str) -> str:
    """
    使用openpyxl的正则表达式清理Excel非法字符
    
    Args:
        value: 待清理的字符串
    
    Returns:
        清理后的字符串
    """
    if not value:
        return value
    return ILLEGAL_CHARACTERS_RE.sub('', value)
