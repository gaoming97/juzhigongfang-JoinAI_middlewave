# 中间件开发对接规范

## 📋 文档概述

本文档为中间件开发、优化和集成提供标准化的对接规范，确保新中间件能够与现有系统无缝集成，并保持一致的质量标准。

## 🎯 核心设计原则

### 1. 职责单一原则
```
✅ 正确示例：
- FileSessionMiddleware: 专注文件会话管理
- MCPToolsMiddleware: 专注MCP工具集成
- LoggerMiddleware: 专注日志记录

❌ 错误示例：
- MixedMiddleware: 同时处理文件、工具、日志等多个功能
```

### 2. 无状态设计模式
```python
# ✅ 推荐：使用ContextVar管理执行状态
class MyMiddleware(AgentMiddleware):
    _context_execution_id: ContextVar[str | None] = ContextVar('exec_id', default=None)
    
    def before_agent(self, state, runtime):
        exec_id = self._generate_id()
        self._context_execution_id.set(exec_id)  # 线程安全的状态管理

# ❌ 避免：使用实例变量存储执行时状态
class BadMiddleware(AgentMiddleware):
    def __init__(self):
        self.current_execution_id = None  # 危险！并发时会被覆盖
```

### 3. 并发安全保证
```python
# 必须考虑LangGraph并行执行特性
import threading

class SafeMiddleware:
    def __init__(self):
        self._lock = threading.Lock()
        self._active_sessions: dict = {}
    
    def _safe_operation(self, session_id, data):
        with self._lock:  # 线程安全操作
            self._active_sessions[session_id] = data
```

## 🏗️ 标准化架构模式

### 1. 类结构模板
```python
from langchain.agents.middleware import AgentMiddleware
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from langchain.agents.middleware import ModelRequest, ModelResponse
    from langgraph.runtime import Runtime

class MyFeatureState(AgentState):
    """定义中间件状态结构"""
    my_field: NotRequired[Annotated[str, PrivateStateAttr]]

class MyFeatureStateUpdate(TypedDict):
    """定义状态更新类型"""
    my_field: str

class MyFeatureMiddleware(AgentMiddleware):
    """中间件核心实现类"""
    
    state_schema = MyFeatureState  # 状态模式绑定
    
    def __init__(self, *, param1: str = "default", param2: int = 10):
        """标准化构造函数
        
        Args:
            param1: 功能参数1说明
            param2: 功能参数2说明
        """
        self.param1 = param1
        self.param2 = param2
        # 只存储配置信息，不存储执行状态
    
    # 必须实现的核心钩子方法
    def before_agent(self, state: MyFeatureState, runtime: Runtime) -> MyFeatureStateUpdate | None:
        """Agent执行前初始化"""
        pass
    
    def after_agent(self, state: MyFeatureState, runtime: Runtime) -> dict | None:
        """Agent执行后清理"""
        pass
    
    # 可选但推荐的钩子方法
    def modify_request(self, request: ModelRequest) -> ModelRequest:
        """请求修改钩子"""
        pass
    
    def wrap_model_call(self, request: ModelRequest, handler) -> ModelResponse:
        """调用包装钩子"""
        pass
    
    # 异步支持（强烈推荐）
    async def abefore_agent(self, state: MyFeatureState, runtime: Runtime) -> MyFeatureStateUpdate | None:
        """异步版本"""
        pass
    
    async def awrap_model_call(self, request: ModelRequest, handler) -> ModelResponse:
        """异步调用包装"""
        pass
```

### 2. 状态管理模式
```python
# 推荐的状态定义模式
class MyMiddlewareState(AgentState):
    # 使用NotRequired表示可选字段
    # 使用PrivateStateAttr标记私有状态
    feature_enabled: NotRequired[Annotated[bool, PrivateStateAttr]]
    feature_data: NotRequired[Annotated[dict, PrivateStateAttr]]
    feature_cache: NotRequired[Annotated[dict, PrivateStateAttr]]

# 状态更新类型
class MyMiddlewareStateUpdate(TypedDict):
    feature_enabled: bool
    feature_data: dict
    feature_cache: dict

# 状态检查模式
def before_agent(self, state: MyMiddlewareState, runtime) -> MyMiddlewareStateUpdate | None:
    # 检查状态是否已存在
    if "feature_enabled" in state:
        return None  # 已初始化，无需更新
    
    # 返回初始化状态
    return MyMiddlewareStateUpdate(
        feature_enabled=True,
        feature_data={},
        feature_cache={}
    )
```

## 🔧 标准化钩子方法

### 必须实现的钩子
```python
# 1. 生命周期管理钩子
def before_agent(self, state, runtime) -> StateUpdate | None:
    """Agent执行前的准备工作"""
    # 状态初始化、资源配置、环境准备

def after_agent(self, state, runtime) -> dict | None:
    """Agent执行后的清理工作"""
    # 资源释放、状态清理、统计收集

# 2. 请求处理钩子
def modify_request(self, request) -> ModelRequest:
    """修改模型请求"""
    # 系统提示词增强、上下文补充、参数调整

# 3. 调用包装钩子
def wrap_model_call(self, request, handler) -> ModelResponse:
    """包装模型调用"""
    # 计时、重试、缓存、监控等功能实现
```

### 推荐实现的钩子
```python
# 模型调用相关
def before_model(self, state, runtime) -> dict | None:
    """模型调用前处理"""

def after_model(self, state, runtime) -> dict | None:
    """模型调用后处理"""

def wrap_tool_call(self, request, handler) -> ToolMessage:
    """包装工具调用"""

# 异步版本（推荐全部实现）
async def abefore_agent(self, state, runtime) -> StateUpdate | None:
async def aafter_agent(self, state, runtime) -> dict | None:
async def awrap_model_call(self, request, handler) -> ModelResponse:
async def awrap_tool_call(self, request, handler) -> ToolMessage:
```

## 📊 配置管理规范

### 1. 参数设计原则
```python
def __init__(
    self, 
    *,  # 强制关键字参数
    required_param: str,           # 必需参数
    optional_param: int = 10,      # 可选参数（合理默认值）
    enable_feature: bool = True,   # 功能开关
    config_path: Optional[Path] = None  # 配置文件路径
):
    """参数验证和处理"""
    if optional_param <= 0:
        raise ValueError("optional_param must be positive")
    
    self.required_param = required_param
    self.optional_param = optional_param
    self.enable_feature = enable_feature
    self.config_path = Path(config_path) if config_path else None
```

### 2. 环境变量集成
```python
import os

class MyMiddleware:
    def __init__(self, debug_mode: bool = None):
        # 从环境变量获取默认值
        if debug_mode is None:
            debug_mode = os.getenv("MY_MIDDLEWARE_DEBUG", "false").lower() == "true"
        
        self.debug_mode = debug_mode
```

### 3. 配置类模式
```python
from dataclasses import dataclass

@dataclass
class MiddlewareConfig:
    """配置数据类"""
    enabled: bool = True
    timeout: float = 30.0
    max_retries: int = 3
    buffer_size: int = 1024
    
    @classmethod
    def from_dict(cls, config_dict: dict) -> 'MiddlewareConfig':
        """从字典创建配置"""
        return cls(**{k: v for k, v in config_dict.items() if k in cls.__annotations__})

class MyMiddleware:
    def __init__(self, config: MiddlewareConfig = None):
        self.config = config or MiddlewareConfig()
```

## 🔒 安全性规范

### 1. 输入验证
```python
def validate_parameters(self, params: dict) -> tuple[bool, str]:
    """参数验证"""
    required_keys = ["api_key", "endpoint"]
    
    # 必需字段检查
    for key in required_keys:
        if key not in params:
            return False, f"Missing required parameter: {key}"
    
    # 类型和值验证
    if not isinstance(params.get("timeout", 30), (int, float)):
        return False, "timeout must be a number"
    
    if params.get("timeout", 30) <= 0:
        return False, "timeout must be positive"
    
    return True, ""
```

### 2. 路径安全（针对文件操作中间件）
```python
def validate_file_path(self, path: str, base_dir: str) -> tuple[bool, str]:
    """文件路径安全验证"""
    # 长度检查
    if not path or len(path) > 500:
        return False, "Invalid path length"
    
    # 禁止模式检查
    forbidden_patterns = [r'\.\.', r'^/etc/', r'^/proc/']
    for pattern in forbidden_patterns:
        if re.search(pattern, path):
            return False, f"Forbidden path pattern: {pattern}"
    
    # 范围限制检查
    if not path.startswith(base_dir):
        return False, "Path must be within allowed directory"
    
    return True, ""
```

### 3. 异常处理
```python
def safe_execute(self, operation, *args, **kwargs):
    """安全执行包装器"""
    try:
        return operation(*args, **kwargs)
    except SpecificException as e:
        logger.error(f"Known error in {operation.__name__}: {e}")
        # 可能的恢复策略
        return self._fallback_operation(*args, **kwargs)
    except Exception as e:
        logger.exception(f"Unexpected error: {e}")
        # 记录但不中断主流程
        raise  # 或返回默认值
```

## 📈 性能优化规范

### 1. 缓存机制
```python
from functools import lru_cache

class OptimizedMiddleware:
    @lru_cache(maxsize=128)
    def _expensive_computation(self, param):
        """缓存昂贵计算"""
        # 复杂计算逻辑
        return result
    
    def _clear_cache(self):
        """必要时清除缓存"""
        self._expensive_computation.cache_clear()
```

### 2. 异步非阻塞操作
```python
import asyncio

class AsyncMiddleware:
    async def _non_blocking_operation(self, data):
        """非阻塞操作"""
        # 包装阻塞操作
        result = await asyncio.to_thread(blocking_function, data)
        return result
    
    async def _batch_process(self, items):
        """批量异步处理"""
        tasks = [self._process_item(item) for item in items]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return results
```

### 3. 资源管理
```python
class ResourceMiddleware:
    def __init__(self):
        self._resources = {}
        self._cleanup_callbacks = []
    
    def _register_resource(self, key, resource):
        """注册资源"""
        self._resources[key] = resource
        self._cleanup_callbacks.append(lambda: self._cleanup_resource(key))
    
    def _cleanup_resource(self, key):
        """清理特定资源"""
        if key in self._resources:
            resource = self._resources.pop(key)
            if hasattr(resource, 'close'):
                resource.close()
    
    def cleanup_all(self):
        """清理所有资源"""
        for callback in reversed(self._cleanup_callbacks):
            try:
                callback()
            except Exception:
                pass
        self._cleanup_callbacks.clear()
```

## 🧪 测试规范

### 1. 测试结构
```
tests/
└── middleware/
    └── test_my_feature/
        ├── __init__.py
        ├── test_unit.py           # 单元测试
        ├── test_integration.py    # 集成测试
        ├── test_async.py          # 异步测试
        └── conftest.py           # 测试配置
```

### 2. 单元测试模板
```python
import pytest
from unittest.mock import Mock, patch
from middleware.my_feature import MyFeatureMiddleware

class TestMyFeatureMiddleware:
    def setup_method(self):
        """测试前置设置"""
        self.middleware = MyFeatureMiddleware(param1="test", param2=5)
    
    def test_initialization(self):
        """初始化测试"""
        assert self.middleware.param1 == "test"
        assert self.middleware.param2 == 5
    
    def test_before_agent_state_creation(self):
        """状态初始化测试"""
        state = {}
        runtime = Mock()
        
        result = self.middleware.before_agent(state, runtime)
        
        assert result is not None
        assert "my_field" in result
        assert result["my_field"] == "expected_value"
    
    def test_modify_request_enhancement(self):
        """请求修改测试"""
        request = Mock()
        request.system_prompt = "Original prompt"
        request.override = Mock(return_value=request)
        
        modified_request = self.middleware.modify_request(request)
        
        request.override.assert_called_once()
        # 验证修改内容
```

### 3. 异步测试
```python
import pytest

@pytest.mark.asyncio
async def test_async_functionality():
    """异步功能测试"""
    middleware = MyFeatureMiddleware()
    state = {}
    runtime = Mock()
    
    result = await middleware.abefore_agent(state, runtime)
    
    assert result is not None
    # 异步相关的断言
```

## 📝 文档规范

### 1. 类文档模板
```python
class MyFeatureMiddleware(AgentMiddleware):
    """中间件功能的详细描述
    
    详细说明中间件的核心功能、工作原理和使用场景。
    
    主要特性：
    - 特性1：具体描述
    - 特性2：具体描述
    - 性能优势：量化指标
    
    并发安全：
    - 使用ContextVar管理执行状态
    - 线程安全的数据结构
    - 异步友好的设计
    
    Attributes:
        param1: 参数1的详细说明和用途
        param2: 参数2的详细说明和用途
        
    Example:
        >>> middleware = MyFeatureMiddleware(param1="test", param2=5)
        >>> # 集成使用示例...
        
    Note:
        重要注意事项或使用限制
        
    Warning:
        警告信息，如已弃用的功能
    """
```

### 2. 方法文档规范
```python
def before_agent(
    self, 
    state: MyFeatureState, 
    runtime: Runtime
) -> MyFeatureStateUpdate | None:
    """在Agent执行前执行的钩子方法
    
    详细描述该方法的作用、行为和实现逻辑。
    
    Args:
        state: 当前Agent状态，包含消息历史和其他上下文信息
        runtime: 运行时上下文，提供访问配置和工具的能力
        
    Returns:
        状态更新字典，如果不需要更新则返回None
        
    Raises:
        SpecificException: 在特定条件下可能抛出的异常
        
    Example:
        >>> result = middleware.before_agent(state, runtime)
        >>> print(result)
        {'my_field': 'initialized_value'}
        
    Note:
        这个方法在每次Agent调用时都会执行
    """
```

## 🚀 集成部署规范

### 1. 项目集成方式
```python
# 在Agent配置中的标准集成
def create_agent_with_middleware():
    # 创建中间件实例
    my_middleware = MyFeatureMiddleware(
        param1="production_value",
        param2=20,
        enable_feature=True
    )
    
    # 集成到Agent middleware栈中
    agent = create_deep_agent(
        model=your_model,
        middleware=[
            LoggerMiddleware(),        # 日志记录（推荐首位）
            PreprocessingMiddleware(), # 预处理
            my_middleware,             # 你的中间件
            SkillsMiddleware(),        # 技能管理
            MCPToolsMiddleware(),      # MCP工具
            # 其他中间件...
        ],
        backend=make_backend
    )
    
    return agent
```

### 2. 配置管理集成
```python
# 项目级配置文件集成
MIDDLEWARE_CONFIG = {
    "my_feature": {
        "enabled": True,
        "param1": "configured_value",
        "param2": 15,
        "debug_mode": False,
        "environment": "production"
    }
}

# 使用配置创建中间件
def create_configured_middleware():
    config = MIDDLEWARE_CONFIG["my_feature"]
    if config["enabled"]:
        return MyFeatureMiddleware(
            param1=config["param1"],
            param2=config["param2"],
            debug_mode=config["debug_mode"]
        )
    return None
```

## 📊 监控和可观测性

### 1. 日志记录规范
```python
import logging

logger = logging.getLogger(__name__)

class ObservableMiddleware:
    def _log_operation(self, level: str, operation: str, **kwargs):
        """标准化日志记录"""
        execution_id = self._context_execution_id.get() or "unknown"
        
        log_message = f"[{self.__class__.__name__}:{execution_id}] {operation}"
        if kwargs:
            log_message += f" | Data: {kwargs}"
            
        getattr(logger, level.lower())(log_message)
    
    def before_agent(self, state, runtime):
        self._log_operation("info", "Agent execution started", 
                          param1=self.param1, param2=self.param2)
```

### 2. 性能指标收集
```python
import time
from prometheus_client import Counter, Histogram

# 定义监控指标
REQUEST_COUNT = Counter('my_middleware_requests_total', 'Total requests')
REQUEST_DURATION = Histogram('my_middleware_duration_seconds', 'Request duration')

class MonitoredMiddleware:
    def wrap_model_call(self, request, handler):
        REQUEST_COUNT.inc()
        
        start_time = time.time()
        try:
            result = handler(request)
            return result
        finally:
            duration = time.time() - start_time
            REQUEST_DURATION.observe(duration)
            if duration > 1.0:  # 性能警告阈值
                logger.warning(f"Slow operation detected: {duration:.2f}s")
```

## 🔄 版本兼容性

### 1. 向后兼容性保证
```python
class VersionSafeMiddleware:
    def __init__(self, old_param=None, new_param=None, **kwargs):
        # 旧参数兼容性处理
        if old_param is not None:
            import warnings
            warnings.warn(
                "old_param is deprecated, use new_param instead",
                DeprecationWarning,
                stacklevel=2
            )
            new_param = old_param if new_param is None else new_param
        
        self.new_param = new_param
        # 处理其他参数...
```

### 2. 版本迁移指南
```python
# 版本升级时的迁移辅助
def migrate_config(old_config: dict) -> dict:
    """配置迁移函数"""
    new_config = old_config.copy()
    
    # 参数名称迁移
    if "old_name" in new_config:
        new_config["new_name"] = new_config.pop("old_name")
    
    # 默认值更新
    new_config.setdefault("new_feature", True)
    
    return new_config
```

## 🆘 故障排除指南

### 1. 常见问题检查清单
- [ ] 中间件是否正确初始化
- [ ] 必需参数是否提供
- [ ] 后端连接是否正常
- [ ] 配置文件路径是否正确
- [ ] 权限设置是否合适
- [ ] 并发安全措施是否到位
- [ ] 异常处理是否完善
- [ ] 日志级别是否适当

### 2. 调试技巧
```python
class DebuggableMiddleware:
    def __init__(self, debug_mode: bool = False):
        self.debug_mode = debug_mode
    
    def _debug_log(self, message: str, data: dict = None):
        """调试日志"""
        if self.debug_mode:
            logger.debug(f"[DEBUG] {message}")
            if data:
                logger.debug(f"[DEBUG] Data: {data}")
    
    def _state_checkpoint(self, state: dict, checkpoint: str):
        """状态检查点"""
        if self.debug_mode:
            logger.debug(f"[CHECKPOINT:{checkpoint}] State keys: {list(state.keys())}")
```

---

*规范版本：1.0 | 最后更新：2026年2月*
*适用范围：所有新开发和优化的中间件组件*