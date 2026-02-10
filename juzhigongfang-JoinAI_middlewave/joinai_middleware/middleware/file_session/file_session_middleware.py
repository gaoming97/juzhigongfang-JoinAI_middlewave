"""文件会话管理中间件

为每个会话自动生成专属文件夹，自动扫描新增文件并将其路径信息注入到用户消息中，
使AI能够识别和读取相关文件内容。

## 核心功能
1. 会话文件夹自动创建和管理
2. 文件变化自动检测
3. 安全路径验证
4. 文件路径信息注入到用户消息

## 使用示例
```python
from middleware.file_session import FileSessionMiddleware

middleware = FileSessionMiddleware(
    base_directory="/shared/sessions",
    scan_interval=5.0  # 扫描间隔秒数
)

agent = create_deep_agent(
    model=model,
    middleware=[middleware, ...]
)
```
"""

from __future__ import annotations

import logging
import time
from typing import TYPE_CHECKING, Any, TypedDict
try:
    from typing import NotRequired
except ImportError:
    from typing_extensions import NotRequired

from langchain.agents.middleware.types import AgentMiddleware, AgentState, ModelRequest
from langgraph.runtime import Runtime

from .utils import (
    extract_thread_id_from_state,
    format_file_paths_for_message,
    get_session_directory,
    scan_new_files,
    scan_new_files_sync,
    validate_file_path,
)

if TYPE_CHECKING:
    from deepagents.backends.protocol import BACKEND_TYPES, BackendProtocol

logger = logging.getLogger(__name__)


class FileSessionState(AgentState):
    """文件会话中间件的状态结构"""
    
    session_file_dir: NotRequired[str]
    """会话专属文件目录路径"""
    
    last_scan_time: NotRequired[float]
    """上次文件扫描的时间戳"""
    
    known_files: NotRequired[set[str]]
    """已知文件路径集合，用于检测新增文件"""


class FileSessionStateUpdate(TypedDict):
    """文件会话状态更新"""
    
    session_file_dir: str
    last_scan_time: float
    known_files: set[str]


class FileSessionMiddleware(AgentMiddleware):
    """文件会话管理中间件
    
    自动为每个会话创建专属文件夹，扫描新增文件，并将文件信息注入到用户消息中。
    
    Attributes:
        base_directory: 会话文件的基础存储目录
        scan_interval: 文件扫描间隔（秒），默认5秒
        state_schema: 中间件状态模式
    """
    
    state_schema = FileSessionState
    
    def __init__(
        self, 
        *, 
        backend: BACKEND_TYPES,
        base_directory: str = "/shared/sessions",
        scan_interval: float = 5.0
    ) -> None:
        """初始化文件会话中间件
        
        Args:
            backend: 后端存储实例或工厂函数
            base_directory: 会话文件的基础存储目录
            scan_interval: 文件扫描间隔（秒）
        """
        self._backend = backend
        self.base_directory = base_directory
        self.scan_interval = scan_interval
        super().__init__()
    
    def _get_backend(self, state: FileSessionState, runtime: Runtime) -> BackendProtocol:
        """解析后端实例（支持工厂函数）"""
        if callable(self._backend):
            # 如果是工厂函数，调用它获取后端实例
            from langchain_core.runnables import RunnableConfig
            from langgraph.prebuilt import ToolRuntime
            
            config = RunnableConfig()  # 或从实际环境中获取
            tool_runtime = ToolRuntime(
                state=state,
                context=runtime.context,
                stream_writer=runtime.stream_writer,
                store=runtime.store,
                config=config,
                tool_call_id=None,
            )
            backend = self._backend(tool_runtime)
            if backend is None:
                raise AssertionError("FileSessionMiddleware 需要有效的后端实例")
            return backend
        
        return self._backend
    
    def _ensure_session_directory(
        self, 
        backend: BackendProtocol, 
        session_dir: str
    ) -> bool:
        """确保会话目录存在
        
        Args:
            backend: 后端存储实例
            session_dir: 会话目录路径
            
        Returns:
            目录创建是否成功
        """
        try:
            # 检查目录是否存在
            dir_info = backend.info(session_dir)
            if dir_info and dir_info.get("is_dir"):
                return True
        except Exception:
            pass
        
        try:
            # 创建目录
            backend.mkdir(session_dir, parents=True, exist_ok=True)
            logger.info("创建会话目录: %s", session_dir)
            return True
        except Exception as e:
            logger.error("创建会话目录失败 %s: %s", session_dir, str(e))
            return False
    
    def before_agent(
        self, 
        state: FileSessionState, 
        runtime: Runtime,
        *args: Any,
        **kwargs: Any
    ) -> FileSessionStateUpdate | None:
        """Agent执行前的初始化处理
        
        为会话创建专属文件夹，初始化状态变量。
        
        Args:
            state: 当前Agent状态
            runtime: 运行时上下文
            
        Returns:
            状态更新字典，或None表示无需更新
        """
        # 如果状态已经初始化，直接返回
        if "session_file_dir" in state:
            return None
        
        # 提取线程ID
        thread_id = extract_thread_id_from_state(state)
        if not thread_id:
            logger.warning("无法获取线程ID，跳过文件会话初始化")
            return None
        
        # 生成会话目录路径
        session_dir = get_session_directory(thread_id, self.base_directory)
        
        # 验证路径安全性
        is_valid, error_msg = validate_file_path(session_dir, self.base_directory)
        if not is_valid:
            logger.error("会话目录路径无效: %s", error_msg)
            return None
        
        # 获取后端实例
        try:
            backend = self._get_backend(state, runtime)
        except Exception as e:
            logger.error("获取后端实例失败: %s", str(e))
            return None
        
        # 确保目录存在
        if not self._ensure_session_directory(backend, session_dir):
            return None
        
        # 初始化状态
        initial_state = FileSessionStateUpdate(
            session_file_dir=session_dir,
            last_scan_time=time.time(),
            known_files=set()
        )
        
        logger.info("初始化文件会话状态，目录: %s", session_dir)
        return initial_state
    
    async def abefore_agent(
        self, 
        state: FileSessionState, 
        runtime: Runtime,
        *args: Any,
        **kwargs: Any
    ) -> FileSessionStateUpdate | None:
        """异步版本的before_agent方法"""
        return self.before_agent(state, runtime, *args, **kwargs)
    
    def modify_request(self, request: ModelRequest) -> ModelRequest:
        """修改模型请求，在用户消息中注入文件路径信息
        
        Args:
            request: 原始模型请求
            
        Returns:
            修改后的模型请求
        """
        # 检查是否有文件会话状态
        session_dir = request.state.get("session_file_dir")
        if not session_dir:
            return request
        
        known_files = request.state.get("known_files", set())
        last_scan_time = request.state.get("last_scan_time", 0.0)
        
        # 检查是否需要扫描（基于时间间隔）
        current_time = time.time()
        if current_time - last_scan_time < self.scan_interval:
            return request
        
        # 执行文件扫描
        try:
            backend = self._get_backend(request.state, request.runtime)
            current_files, new_files = scan_new_files_sync(
                backend, session_dir, known_files, last_scan_time
            )
            
            if new_files:
                # 格式化文件路径信息
                file_message = format_file_paths_for_message(new_files, session_dir)
                
                # 更新状态
                request.state["known_files"] = current_files
                request.state["last_scan_time"] = current_time
                
                # 注入到用户消息中
                if request.user_message:
                    modified_message = request.user_message + file_message
                    logger.info("检测到 %d 个新文件，注入消息中", len(new_files))
                    return request.override(user_message=modified_message)
                else:
                    # 如果没有用户消息，创建一个新的
                    logger.info("检测到 %d 个新文件，创建提示消息", len(new_files))
                    return request.override(user_message=file_message.lstrip())
            
            # 没有新文件，但仍需更新扫描时间
            request.state["last_scan_time"] = current_time
            request.state["known_files"] = current_files
            
        except Exception as e:
            logger.error("文件扫描过程中出错: %s", str(e))
            # 出错时不修改请求，继续正常流程
        
        return request
    
    def wrap_model_call(
        self,
        request: ModelRequest,
        handler,
    ):
        """包装模型调用，注入文件信息"""
        modified_request = self.modify_request(request)
        return handler(modified_request)
    
    async def awrap_model_call(
        self,
        request: ModelRequest,
        handler,
    ):
        """异步版本的wrap_model_call"""
        modified_request = self.modify_request(request)
        return await handler(modified_request)


# 导出公共接口
__all__ = ["FileSessionMiddleware", "FileSessionState"]