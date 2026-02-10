"""文件会话管理工具函数

包含文件扫描、路径验证、安全检查等核心功能。
"""

from __future__ import annotations

import logging
import re
from pathlib import PurePosixPath
from typing import TYPE_CHECKING, Set

if TYPE_CHECKING:
    from deepagents.backends.protocol import BackendProtocol

logger = logging.getLogger(__name__)

# 安全配置常量
FORBIDDEN_PATH_PATTERNS = [
    r'\.\.',           # 父目录引用
    r'/\.\./',         # 路径中的父目录引用
    r'^/etc/',         # 系统敏感目录
    r'^/proc/',        # 进程信息目录
    r'^/sys/',         # 系统目录
    r'^/dev/',         # 设备目录
    r'^/~/',           # 用户主目录
]

# 路径长度限制
MAX_PATH_LENGTH = 500
MIN_PATH_LENGTH = 1

def validate_file_path(path: str, base_directory: str) -> tuple[bool, str]:
    """验证文件路径的安全性
    
    Args:
        path: 待验证的文件路径
        base_directory: 基础目录路径
        
    Returns:
        (is_valid, error_message) 元组
    """
    # 基本长度检查
    if not path or len(path) < MIN_PATH_LENGTH:
        return False, "路径不能为空"
    
    if len(path) > MAX_PATH_LENGTH:
        return False, f"路径长度超出限制 ({MAX_PATH_LENGTH} 字符)"
    
    # 检查禁止的路径模式
    for pattern in FORBIDDEN_PATH_PATTERNS:
        if re.search(pattern, path):
            return False, f"路径包含禁止访问的内容: {pattern}"
    
    # 使用 PurePosixPath 进行标准化路径处理
    try:
        normalized_path = str(PurePosixPath(path))
        normalized_base = str(PurePosixPath(base_directory))
    except Exception as e:
        return False, f"路径格式无效: {str(e)}"
    
    # 确保路径在基础目录内（防止路径遍历）
    if not normalized_path.startswith(normalized_base):
        return False, "路径必须在会话目录内"
    
    # 检查路径是否指向目录而非文件
    if path.endswith('/') or normalized_path.endswith('/'):
        return False, "路径必须指向具体文件，不能是目录"
    
    return True, ""

def get_session_directory(thread_id: str, base_directory: str) -> str:
    """根据线程ID生成会话专属目录路径
    
    Args:
        thread_id: 会话线程ID
        base_directory: 基础目录路径
        
    Returns:
        完整的会话目录路径，格式为 {base_directory}/{thread_id}/raw
    """
    if not thread_id:
        raise ValueError("thread_id 不能为空")
    
    # 使用 PurePosixPath 确保跨平台兼容性
    # 目录结构: {base_directory}/{thread_id}/raw
    # 例如: .cache/session_123/raw
    session_dir = str(PurePosixPath(base_directory) / thread_id / "raw")
    return session_dir

async def scan_new_files(
    backend: BackendProtocol, 
    session_dir: str, 
    known_files: Set[str],
    last_scan_time: float = 0.0
) -> tuple[Set[str], list[str]]:
    """扫描会话目录中的新增文件
    
    Args:
        backend: 后端存储实例
        session_dir: 会话目录路径
        known_files: 已知文件集合
        last_scan_time: 上次扫描时间戳
        
    Returns:
        (updated_known_files, new_file_paths) 元组
    """
    try:
        # 获取目录中的所有文件信息
        file_infos = await backend.als_info(session_dir)
        
        current_files = set()
        new_files = []
        
        for file_info in file_infos:
            # 跳过目录
            if file_info.get("is_dir", False):
                continue
                
            file_path = file_info.get("path", "")
            if not file_path:
                continue
            
            # 验证文件路径安全性
            is_valid, error_msg = validate_file_path(file_path, session_dir)
            if not is_valid:
                logger.warning("跳过不安全的文件路径 %s: %s", file_path, error_msg)
                continue
            
            current_files.add(file_path)
            
            # 检查是否为新增文件
            if file_path not in known_files:
                new_files.append(file_path)
        
        return current_files, new_files
        
    except Exception as e:
        logger.error("扫描文件时发生错误: %s", str(e))
        return known_files, []

def scan_new_files_sync(
    backend: BackendProtocol, 
    session_dir: str, 
    known_files: Set[str],
    last_scan_time: float = 0.0
) -> tuple[Set[str], list[str]]:
    """扫描会话目录中的新增文件（同步版本）
    
    Args:
        backend: 后端存储实例
        session_dir: 会话目录路径
        known_files: 已知文件集合
        last_scan_time: 上次扫描时间戳
        
    Returns:
        (updated_known_files, new_file_paths) 元组
    """
    try:
        # 获取目录中的所有文件信息
        file_infos = backend.ls_info(session_dir)
        
        current_files = set()
        new_files = []
        
        for file_info in file_infos:
            # 跳过目录
            if file_info.get("is_dir", False):
                continue
                
            file_path = file_info.get("path", "")
            if not file_path:
                continue
            
            # 验证文件路径安全性
            is_valid, error_msg = validate_file_path(file_path, session_dir)
            if not is_valid:
                logger.warning("跳过不安全的文件路径 %s: %s", file_path, error_msg)
                continue
            
            current_files.add(file_path)
            
            # 检查是否为新增文件
            if file_path not in known_files:
                new_files.append(file_path)
        
        return current_files, new_files
        
    except Exception as e:
        logger.error("扫描文件时发生错误: %s", str(e))
        return known_files, []

def format_file_paths_for_message(file_paths: list[str], session_dir: str) -> str:
    """将文件路径格式化为适合注入用户消息的文本
    
    Args:
        file_paths: 文件路径列表
        session_dir: 会话目录路径
        
    Returns:
        格式化的文件信息字符串
    """
    if not file_paths:
        return ""
    
    # 移除基础路径前缀，使路径更简洁
    try:
        base_path_obj = PurePosixPath(session_dir)
        formatted_paths = []
        
        for file_path in file_paths:
            path_obj = PurePosixPath(file_path)
            # 计算相对路径
            try:
                relative_path = path_obj.relative_to(base_path_obj)
                formatted_paths.append(str(relative_path))
            except ValueError:
                # 如果无法计算相对路径，使用完整路径
                formatted_paths.append(file_path)
        
        if len(formatted_paths) == 1:
            return f"\n\n检测到新文件: {formatted_paths[0]}\n请查看此文件内容。"
        else:
            files_list = "\n".join([f"- {path}" for path in formatted_paths])
            return f"\n\n检测到 {len(formatted_paths)} 个新文件:\n{files_list}\n请查看这些文件内容。"
            
    except Exception as e:
        logger.error("格式化文件路径时出错: %s", str(e))
        # 出错时返回原始路径
        if len(file_paths) == 1:
            return f"\n\n检测到新文件: {file_paths[0]}\n请查看此文件内容。"
        else:
            files_list = "\n".join([f"- {path}" for path in file_paths])
            return f"\n\n检测到 {len(file_paths)} 个新文件:\n{files_list}\n请查看这些文件内容。"

def extract_thread_id_from_state(state):
    """从状态中提取线程ID
    
    Args:
        state: Agent状态字典
        
    Returns:
        线程ID，如果找不到则返回None
    """
    # 尝试多种可能的线程ID字段名
    thread_id_keys = ['thread_id', 'threadId', 'session_id', 'sessionId']
    
    for key in thread_id_keys:
        thread_id = state.get(key)
        if thread_id and isinstance(thread_id, str) and thread_id.strip():
            return thread_id.strip()
    
    # 如果在状态中找不到，尝试从配置中获取
    config = state.get('config', {})
    if isinstance(config, dict):
        for key in thread_id_keys:
            thread_id = config.get(key)
            if thread_id and isinstance(thread_id, str) and thread_id.strip():
                return thread_id.strip()
    
    return None