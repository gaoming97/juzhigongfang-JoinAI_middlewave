# FileSessionMiddleware 原理详解

## 目录

1. [核心概念](#核心概念)
2. [工作原理](#工作原理)
3. [技术架构](#技术架构)
4. [数据流图](#数据流图)
5. [代码实现详解](#代码实现详解)
6. [安全机制](#安全机制)
7. [性能优化](#性能优化)

---

## 核心概念

### 什么是 FileSessionMiddleware？

`FileSessionMiddleware` 是一个会话文件管理中间件，它的核心作用是：

1. **自动会话隔离**：为每个用户会话创建独立的文件存储空间
2. **智能文件检测**：自动扫描并检测用户上传的新文件
3. **无缝消息注入**：将文件路径信息自动注入到 AI 模型的输入消息中
4. **安全路径管理**：提供安全的文件访问机制

### 为什么需要这个中间件？

**问题场景**：
- 用户上传文件后，AI 模型不知道文件在哪里
- 需要手动告诉模型文件路径，体验不好
- 多用户场景下，文件可能互相干扰

**解决方案**：
```
用户上传 → 中间件检测 → 自动注入 → AI 读取文件
```

---

## 工作原理

### 整体流程

```
┌─────────────┐
│   用户      │
└──────┬──────┘
       │ 1. 上传文件
       ▼
┌─────────────┐
│   前端 API  │
│  /upload    │
└──────┬──────┘
       │ 2. 保存到 .cache/{threadId}/raw/
       ▼
┌─────────────────────────────┐
│  FileSessionMiddleware      │
│  - before_agent()           │  3. 创建会话目录
│  - modify_request()         │  4. 扫描新文件
└──────┬──────────────────────┘
       │ 5. 注入文件路径到消息
       ▼
┌─────────────┐
│ AI 模型     │
│ 读取文件    │
└─────────────┘
```

### 详细步骤说明

#### 步骤 1：用户上传文件

```typescript
// 前端代码
const formData = new FormData();
formData.append('file', file);
formData.append('threadId', threadId);

await apiClient.fileUpload(formData);
```

#### 步骤 2：前端 API 保存文件

```python
# backend/api/file/upload/route.py
savePath = join(threadId, "raw", saveName)  # 生成路径
fullPath = join(SAVE_DIRECTORY, savePath)   # 完整路径
# 保存到: .cache/{threadId}/raw/{uuid}.{filename}
```

#### 步骤 3：中间件初始化会话

```python
# file_session_middleware.py
def before_agent(self, state, runtime):
    # 提取 thread_id
    thread_id = extract_thread_id_from_state(state)

    # 生成会话目录
    session_dir = get_session_directory(thread_id, self.base_directory)
    # 结果: .cache/{thread_id}/raw

    # 创建目录
    backend.mkdir(session_dir, parents=True, exist_ok=True)

    # 初始化状态
    return FileSessionStateUpdate(
        session_file_dir=session_dir,
        known_files=set(),
        last_scan_time=time.time()
    )
```

#### 步骤 4：扫描新文件

```python
# modify_request 方法
def modify_request(self, request):
    # 获取会话目录
    session_dir = request.state.get("session_file_dir")
    known_files = request.state.get("known_files", set())

    # 扫描文件
    current_files, new_files = scan_new_files_sync(
        backend, session_dir, known_files
    )

    # 如果有新文件
    if new_files:
        # 格式化文件路径
        file_message = format_file_paths_for_message(new_files, session_dir)
        # 例如: "\n\n检测到新文件: abc123-test.txt\n请查看此文件内容。"

        # 注入到用户消息
        modified_message = request.user_message + file_message
        return request.override(user_message=modified_message)
```

#### 步骤 5：AI 模型处理

```
用户原始消息: "请分析这个文件"

注入后消息:
"请分析这个文件

检测到新文件: abc123-test.txt
请查看此文件内容。"

AI: 我已经读取了 abc123-test.txt 文件，内容如下...
```

---

## 技术架构

### 核心组件

```
FileSessionMiddleware
├── 状态管理
│   ├── session_file_dir (会话目录路径)
│   ├── last_scan_time (上次扫描时间)
│   └── known_files (已知文件集合)
│
├── 生命周期钩子
│   ├── before_agent() / abefore_agent()
│   ├── modify_request()
│   └── wrap_model_call() / awrap_model_call()
│
└── 工具函数
    ├── get_session_directory() - 生成会话目录
    ├── validate_file_path() - 路径安全验证
    ├── scan_new_files_sync() - 同步文件扫描
    └── format_file_paths_for_message() - 格式化文件路径
```

### 目录结构设计

```
.cache/                                    # 基础目录（CACHE_DIR）
├── session_abc123/                        # 会话目录（thread_id）
│   └── raw/                               # 原始文件子目录
│       ├── a1b2c3-test.txt               # 用户上传的文件
│       ├── d4e5f6-report.pdf
│       └── g7h8i9-data.csv
├── session_def456/
│   └── raw/
│       └── j0k1l2-image.png
└── ...
```

**为什么使用 `/raw` 子目录？**
- 便于扩展（未来可以有 `/processed`、`/output` 等）
- 与前端上传路径保持一致
- 清晰的目录层次结构

---

## 数据流图

### 消息注入流程

```
┌─────────────────────────────────────────────────────────────┐
│                    before_agent() 钩子                        │
├─────────────────────────────────────────────────────────────┤
│ 1. 提取 thread_id                                            │
│ 2. 生成会话目录路径: .cache/{thread_id}/raw                  │
│ 3. 创建目录                                                   │
│ 4. 初始化状态: {                                             │
│      session_file_dir: "...",                                │
│      known_files: set(),                                     │
│      last_scan_time: current_time                            │
│    }                                                         │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                 modify_request() 钩子                         │
├─────────────────────────────────────────────────────────────┤
│ 1. 检查是否需要扫描（时间间隔 > 5秒）                         │
│ 2. 扫描会话目录: .cache/{thread_id}/raw                      │
│ 3. 对比已知文件集合，找出新文件                               │
│ 4. 如果有新文件:                                              │
│    a. 格式化文件路径                                          │
│    b. 追加到用户消息                                          │
│    c. 更新已知文件集合                                        │
│ 5. 返回修改后的请求                                           │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                      wrap_model_call()                        │
├─────────────────────────────────────────────────────────────┤
│ 1. 调用 modify_request() 获取修改后的请求                     │
│ 2. 执行原始的模型调用 handler                                 │
│ 3. 返回模型响应                                               │
└──────────────────────────┬──────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────┐
│                        AI 模型                                 │
├─────────────────────────────────────────────────────────────┤
│ 收到消息: "用户消息\n\n检测到新文件: xxx\n请查看此文件内容。"  │
│ 调用 files 工具读取文件                                       │
│ 返回分析结果                                                 │
└─────────────────────────────────────────────────────────────┘
```

### 文件扫描流程

```
scan_new_files_sync(backend, session_dir, known_files)
│
├─ 1. backend.ls_info(session_dir)
│   └─ 获取目录中的所有文件信息
│
├─ 2. 遍历文件列表
│   ├─ 跳过目录
│   ├─ 验证路径安全性
│   ├─ 添加到 current_files 集合
│   └─ 如果不在 known_files 中 → 添加到 new_files 列表
│
├─ 3. 返回结果
│   └─ (current_files, new_files)
│
└─ 4. 更新状态
    ├─ known_files = current_files
    └─ last_scan_time = current_time
```

---

## 代码实现详解

### 1. 路径生成函数

```python
def get_session_directory(thread_id: str, base_directory: str) -> str:
    """
    生成会话目录路径

    输入: thread_id="session_123", base_directory=".cache"
    输出: ".cache/session_123/raw"

    关键点:
    - 使用 PurePosixPath 确保跨平台兼容性
    - 固定添加 "/raw" 子目录
    - 与前端上传路径完全匹配
    """
    if not thread_id:
        raise ValueError("thread_id 不能为空")

    # PurePosixPath 确保路径格式统一（使用 / 而非 \）
    session_dir = str(PurePosixPath(base_directory) / thread_id / "raw")
    return session_dir
```

### 2. 路径验证函数

```python
def validate_file_path(path: str, base_directory: str) -> tuple[bool, str]:
    """
    验证文件路径的安全性

    安全检查:
    1. 路径长度限制（1-500 字符）
    2. 禁止路径遍历（..）
    3. 禁止系统敏感目录（/etc/, /proc/ 等）
    4. 确保路径在基础目录内

    返回: (is_valid, error_message)
    """
    # 长度检查
    if not path or len(path) < MIN_PATH_LENGTH:
        return False, "路径不能为空"
    if len(path) > MAX_PATH_LENGTH:
        return False, f"路径长度超出限制"

    # 模式检查（防止路径遍历）
    for pattern in FORBIDDEN_PATH_PATTERNS:
        if re.search(pattern, path):
            return False, f"路径包含禁止访问的内容: {pattern}"

    # 路径范围检查
    normalized_path = str(PurePosixPath(path))
    normalized_base = str(PurePosixPath(base_directory))

    if not normalized_path.startswith(normalized_base):
        return False, "路径必须在会话目录内"

    return True, ""
```

### 3. 文件扫描函数（同步版本）

```python
def scan_new_files_sync(
    backend: BackendProtocol,
    session_dir: str,
    known_files: Set[str],
    last_scan_time: float = 0.0
) -> tuple[Set[str], list[str]]:
    """
    扫描会话目录中的新增文件（同步版本）

    工作原理:
    1. 获取目录中的所有文件
    2. 与已知文件集合对比
    3. 找出新增的文件

    返回: (current_files, new_files)
    """
    try:
        # 使用 backend.ls_info() 获取文件列表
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

            # 安全验证
            is_valid, error_msg = validate_file_path(file_path, session_dir)
            if not is_valid:
                logger.warning("跳过不安全的文件路径: %s", error_msg)
                continue

            # 添加到当前文件集合
            current_files.add(file_path)

            # 检查是否为新文件
            if file_path not in known_files:
                new_files.append(file_path)

        return current_files, new_files

    except Exception as e:
        logger.error("扫描文件时发生错误: %s", str(e))
        return known_files, []
```

### 4. 路径格式化函数

```python
def format_file_paths_for_message(file_paths: list[str], session_dir: str) -> str:
    """
    将文件路径格式化为适合注入用户消息的文本

    输入: [".cache/session_123/raw/abc123-test.txt"]
    输出: "\n\n检测到新文件: abc123-test.txt\n请查看此文件内容。"

    关键点:
    - 使用相对路径（移除基础目录前缀）
    - 友好的格式化文本
    - 支持单文件和多文件
    """
    if not file_paths:
        return ""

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

    # 格式化输出
    if len(formatted_paths) == 1:
        return f"\n\n检测到新文件: {formatted_paths[0]}\n请查看此文件内容。"
    else:
        files_list = "\n".join([f"- {path}" for path in formatted_paths])
        return f"\n\n检测到 {len(formatted_paths)} 个新文件:\n{files_list}\n请查看这些文件内容。"
```

---

## 安全机制

### 1. 路径遍历防护

```python
FORBIDDEN_PATH_PATTERNS = [
    r'\.\.',           # 父目录引用
    r'/\.\./',         # 路径中的父目录引用
    r'^/etc/',         # 系统敏感目录
    r'^/proc/',        # 进程信息目录
    r'^/sys/',         # 系统目录
    r'^/dev/',         # 设备目录
    r'^/~/',           # 用户主目录
]
```

**攻击示例**：
```
恶意路径: .cache/session_123/../../etc/passwd
检测: 匹配模式 r'\.\.' → 拒绝访问
```

### 2. 路径范围限制

```python
# 确保文件必须在会话目录内
if not normalized_path.startswith(normalized_base):
    return False, "路径必须在会话目录内"
```

**示例**：
```
会话目录: .cache/session_123/raw
允许: .cache/session_123/raw/test.txt ✓
拒绝: .cache/session_456/raw/test.txt ✗
拒绝: /etc/passwd ✗
```

### 3. 路径长度限制

```python
MAX_PATH_LENGTH = 500
MIN_PATH_LENGTH = 1
```

**目的**：
- 防止超长路径导致缓冲区溢出
- 防止空路径

### 4. 目录权限隔离

```
.cache/
├── session_abc123/  ← 用户 A 的会话
│   └── raw/
├── session_def456/  ← 用户 B 的会话
│   └── raw/
```

**效果**：
- 用户 A 无法访问用户 B 的文件
- 每个会话完全隔离

---

## 性能优化

### 1. 增量文件扫描

```python
# 只检测新增文件，不重复处理已知文件
if file_path not in known_files:
    new_files.append(file_path)
```

**优势**：
- 避免重复处理
- 减少不必要的 IO 操作

### 2. 时间间隔控制

```python
# 默认 5 秒扫描一次
scan_interval = 5.0

if current_time - last_scan_time < self.scan_interval:
    return request  # 跳过本次扫描
```

**优势**：
- 避免频繁扫描
- 降低系统负载

### 3. 路径缓存

```python
# 使用 set() 存储已知文件
known_files: set[str] = set()
```

**优势**：
- O(1) 时间复杂度的查找
- 内存占用小

### 4. 异步支持

```python
# 提供异步版本，支持高并发场景
async def abefore_agent(self, state, runtime):
    return self.before_agent(state, runtime)

async def awrap_model_call(self, request, handler):
    modified_request = self.modify_request(request)
    return await handler(modified_request)
```

---

## 总结

### 核心优势

1. **自动化**：无需手动管理文件路径
2. **安全性**：多层安全防护机制
3. **性能**：增量扫描、时间控制
4. **扩展性**：清晰的架构设计

### 关键设计决策

| 决策点 | 选择 | 原因 |
|--------|------|------|
| 目录结构 | `.cache/{threadId}/raw` | 与前端上传路径匹配，便于扩展 |
| 扫描方式 | 定时扫描 | 实现简单，性能可控 |
| 路径验证 | 白名单 + 黑名单 | 安全性高，灵活性好 |
| 状态管理 | AgentState | 与 LangGraph 无缝集成 |

### 适用场景

✅ 适合：
- 需要文件上传的 AI 应用
- 多用户、多会话场景
- 需要文件隔离的场景

❌ 不适合：
- 超大文件（>100MB）场景
- 实时性要求极高的场景
- 需要复杂文件处理的场景

---

## 扩展建议

### 未来可能的优化方向

1. **文件事件监听**：使用 inotify 替代定时扫描
2. **文件类型过滤**：只处理特定类型的文件
3. **大小限制**：添加文件大小限制
4. **缓存策略**：对文件内容进行缓存
5. **清理机制**：自动清理过期文件
