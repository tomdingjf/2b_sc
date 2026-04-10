"""计时器模块 - 用于性能监控"""

import time
from typing import Dict, Optional
from contextlib import contextmanager
from logger import logger


class Timer:
    """计时器类 - 支持嵌套和多个计时任务"""
    
    def __init__(self):
        self._start_times: Dict[str, float] = {}
        self._elapsed_times: Dict[str, float] = {}
    
    def start(self, name: str = "default"):
        """开始计时"""
        self._start_times[name] = time.time()
        logger.debug(f"⏱️ 开始计时: {name}")
    
    def stop(self, name: str = "default") -> float:
        """
        停止计时并返回耗时（秒）
        
        Returns:
            耗时（秒）
        """
        if name not in self._start_times:
            logger.warning(f"⚠️ 未找到计时器: {name}")
            return 0.0
        
        elapsed = time.time() - self._start_times[name]
        self._elapsed_times[name] = elapsed
        del self._start_times[name]
        
        logger.debug(f"⏱️ 结束计时: {name} - 耗时: {elapsed:.2f}秒")
        return elapsed
    
    def get_elapsed(self, name: str = "default") -> Optional[float]:
        """获取已记录的耗时"""
        return self._elapsed_times.get(name)
    
    def format_elapsed(self, name: str = "default") -> str:
        """
        获取格式化的耗时字符串
        
        Returns:
            格式化的时间字符串，如 "1分23秒" 或 "45.67秒"
        """
        elapsed = self._elapsed_times.get(name)
        if elapsed is None:
            return "未记录"
        
        if elapsed < 60:
            return f"{elapsed:.2f}秒"
        elif elapsed < 3600:
            minutes = int(elapsed // 60)
            seconds = elapsed % 60
            return f"{minutes}分{seconds:.1f}秒"
        else:
            hours = int(elapsed // 3600)
            minutes = int((elapsed % 3600) // 60)
            return f"{hours}小时{minutes}分"
    
    def reset(self):
        """重置所有计时器"""
        self._start_times.clear()
        self._elapsed_times.clear()
        logger.debug("🔄 计时器已重置")


# 全局计时器实例
timer = Timer()


@contextmanager
def timed_task(task_name: str):
    """
    上下文管理器 - 自动计时的任务包装器
    
    Usage:
        with timed_task("数据处理"):
            # 执行任务
            process_data()
    """
    timer.start(task_name)
    try:
        yield
    finally:
        elapsed = timer.stop(task_name)
        logger.info(f"✅ 任务完成: {task_name} - 耗时: {timer.format_elapsed(task_name)}")
