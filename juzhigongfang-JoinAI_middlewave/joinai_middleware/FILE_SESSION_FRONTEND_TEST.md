# FileSessionMiddleware 前端测试指南

## 测试成功标准

### ✅ 功能验证清单

测试 FileSessionMiddleware 是否成功，需要验证以下 5 个方面：

1. **目录自动创建** ✓
   - 会话开始时自动创建 `.cache/{threadId}/raw` 目录
   - 目录结构完整且正确

2. **文件上传成功** ✓
   - 文件能够成功上传到指定目录
   - 文件名包含 UUID 前缀

3. **文件自动检测** ✓
   - 模型能够检测到新上传的文件
   - 文件路径信息正确注入到消息中

4. **路径安全性** ✓
   - 防止路径遍历攻击
   - 禁止访问系统敏感目录

5. **消息注入正确** ✓
   - AI 模型收到包含文件路径的消息
   - 模型能够读取文件内容

---

## 前端页面测试步骤

### 准备工作

1. **确保服务已启动**
   ```bash
   cd /workspace/projects/juzhigongfang-JoinAI_middlewave/joinai_middleware
   # 启动后端服务
   ```

2. **确保前端运行**
   ```bash
   cd /workspace/projects/juzhigongfang-JoinAI_middlewave/frontend
   pnpm dev
   ```

3. **配置环境变量**
   - 检查 `frontend/.env` 中的 `FILE_SAVE_DIRECTORY` 设置
   - 应该指向 `.cache` 目录

### 测试步骤

#### 第一步：开始新会话

1. 打开浏览器，访问前端页面（通常是 `http://localhost:5000`）
2. 点击 **"新建对话"** 或类似按钮
3. 系统会生成一个新的 `thread_id`

**预期结果**：
- 后端会自动创建 `.cache/{threadId}/raw` 目录
- 可以通过检查文件系统验证目录是否创建

#### 第二步：上传文件

1. 在聊天界面找到 **文件上传按钮**（通常是 📎 或 + 图标）
2. 点击上传按钮，选择一个测试文件（例如：`test.txt`、`report.pdf` 等）
3. 等待上传完成

**预期结果**：
- 文件成功上传到 `.cache/{threadId}/raw/` 目录
- 文件名格式为：`{uuid}.{extension}`（例如：`abc123-test.txt`）
- 前端显示上传成功的提示

#### 第三步：发送消息给 AI

1. 在输入框中输入消息，例如：
   ```
   请帮我分析刚才上传的文件
   ```
   或
   ```
   看看上传的文件内容是什么
   ```

2. 点击发送按钮

**预期结果**：
- AI 模型的输入消息会自动包含文件路径信息
- 消息内容类似：
   ```
   请帮我分析刚才上传的文件

   检测到新文件: abc123-test.txt
   请查看此文件内容。
   ```

#### 第四步：验证 AI 响应

**成功的 AI 响应**：
- AI 确认收到文件
- AI 读取并分析文件内容
- AI 返回基于文件内容的结果

**示例对话**：
```
用户: 请帮我分析刚才上传的文件

系统（自动注入）:
检测到新文件: abc123-test.txt
请查看此文件内容。

AI: 我已经读取了您上传的 abc123-test.txt 文件，文件内容如下：

[文件内容...]

分析结果：
...
```

#### 第五步：检查后端日志

**查看后端日志验证**：

```bash
# 查看应用日志
tail -f /app/work/logs/bypass/app.log

# 或查看详细日志
tail -f /app/work/logs/bypass/dev.log
```

**查找关键日志**：
```
创建会话目录: /workspace/.cache/{threadId}/raw
检测到 1 个新文件，注入消息中
```

---

## 手动验证文件系统

### 查看目录结构

```bash
# 进入项目根目录
cd /workspace/projects/juzhigongfang-JoinAI_middlewave

# 查看 .cache 目录
ls -la .cache/

# 查看会话目录
ls -la .cache/{threadId}/

# 查看 raw 子目录
ls -la .cache/{threadId}/raw/
```

**预期输出**：
```
.cache/
├── {threadId}/
│   └── raw/
│       ├── abc123-test.txt
│       └── def456-report.pdf
```

### 验证文件内容

```bash
# 查看文件内容
cat .cache/{threadId}/raw/abc123-test.txt
```

---

## 常见测试场景

### 场景 1：单个文件上传测试

**测试步骤**：
1. 上传一个文本文件
2. 询问 AI 文件内容

**验证点**：
- ✅ 文件上传成功
- ✅ AI 能够读取文件
- ✅ AI 返回正确内容

### 场景 2：多个文件上传测试

**测试步骤**：
1. 连续上传 2-3 个文件
2. 询问 AI 关于这些文件的问题

**验证点**：
- ✅ 所有文件都上传成功
- ✅ AI 检测到多个文件
- ✅ AI 能够读取所有文件

### 场景 3：文件格式测试

**测试文件类型**：
- 文本文件：`.txt`, `.md`, `.csv`
- 文档文件：`.pdf`, `.docx`
- 图片文件：`.png`, `.jpg`（如果支持）

**验证点**：
- ✅ 不同格式文件都能上传
- ✅ AI 能够识别文件类型
- ✅ AI 正确处理文件内容

### 场景 4：会话隔离测试

**测试步骤**：
1. 在会话 A 上传文件 A
2. 在会话 B 上传文件 B
3. 在会话 A 询问文件

**验证点**：
- ✅ 会话 A 只能看到文件 A
- ✅ 会话 B 只能看到文件 B
- ✅ 会话之间不会互相干扰

---

## 自动化测试脚本

### 运行后端测试

```bash
cd /workspace/projects/juzhigongfang-JoinAI_middlewave/joinai_middleware

# 运行简化版测试
python test_file_session_simple.py
```

**测试输出**：
```
✓ 所有测试通过！FileSessionMiddleware 功能正常
```

---

## 故障排查

### 问题 1：文件上传失败

**可能原因**：
- 目录权限不足
- 磁盘空间不足
- 后端服务未启动

**解决方案**：
```bash
# 检查目录权限
ls -la .cache/

# 检查磁盘空间
df -h

# 检查后端服务
ps aux | grep python
```

### 问题 2：AI 未检测到文件

**可能原因**：
- 扫描间隔未到
- 中间件未正确初始化
- 文件路径错误

**解决方案**：
```bash
# 检查中间件配置
# 查看 deepagents_agent.py 中的 file_session_middleware 配置

# 检查日志
tail -f /app/work/logs/bypass/app.log | grep -i file
```

### 问题 3：路径注入失败

**可能原因**：
- `modify_request` 方法未调用
- `scan_new_files_sync` 函数出错

**解决方案**：
```bash
# 查看详细日志
tail -f /app/work/logs/bypass/dev.log

# 检查文件扫描逻辑
# 查看 file_session_middleware.py 中的 modify_request 方法
```

---

## 成功的完整测试流程示例

### 测试记录

```
时间: 2025-02-10 11:30:00
操作者: 测试用户
会话 ID: abc123-def456-ghi789

测试步骤:
1. [✓] 开始新会话
   - 创建目录: .cache/abc123-def456-ghi789/raw

2. [✓] 上传文件 test.txt
   - 保存路径: .cache/abc123-def456-ghi789/raw/a1b2c3-test.txt

3. [✓] 发送消息: "请分析这个文件"
   - 注入内容: "检测到新文件: a1b2c3-test.txt\n请查看此文件内容。"

4. [✓] AI 响应
   - 确认收到文件
   - 返回分析结果

测试结果: 成功 ✓
```

---

## 测试检查清单

在测试完成后，请确认以下所有项目：

- [ ] 目录 `.cache/{threadId}/raw` 已创建
- [ ] 文件成功上传到 raw 目录
- [ ] 文件名包含 UUID 前缀
- [ ] AI 收到包含文件路径的消息
- [ ] AI 能够读取文件内容
- [ ] 后端日志显示文件检测成功
- [ ] 会话之间文件隔离正常
- [ ] 多文件上传正常工作
- [ ] 路径安全验证通过

---

## 下一步

如果所有测试都通过，说明 `FileSessionMiddleware` 已经成功集成并正常工作。

如果遇到问题，请参考：
- 故障排查部分
- 后端日志
- 源代码中的注释和文档
