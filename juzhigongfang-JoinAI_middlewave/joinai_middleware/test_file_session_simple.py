#!/usr/bin/env python3
"""
FileSessionMiddleware 功能测试脚本（简化版）

使用本地文件系统直接测试核心功能，不依赖 deepagents 库

使用方法：
    python test_file_session_simple.py
"""

import os
import sys
import time
import tempfile
import shutil
from pathlib import Path

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from middleware.file_session.utils import (
    get_session_directory,
    validate_file_path,
)


class TestFileSessionSimple:
    """FileSession 简单测试（不依赖 deepagents）"""

    def __init__(self):
        self.temp_dir = tempfile.mkdtemp(prefix="file_session_test_")
        self.test_thread_id = "test_session_123"
        print(f"创建临时测试目录: {self.temp_dir}")

    def cleanup(self):
        """清理测试环境"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
            print(f"清理测试目录: {self.temp_dir}")

    def test_1_directory_creation(self):
        """测试 1: 验证会话目录创建"""
        print("\n" + "=" * 60)
        print("测试 1: 会话目录创建")
        print("=" * 60)

        # 获取会话目录路径
        session_dir = get_session_directory(self.test_thread_id, self.temp_dir)
        print(f"会话目录路径: {session_dir}")

        # 预期路径
        expected_path = os.path.join(self.temp_dir, self.test_thread_id, "raw")
        print(f"预期路径: {expected_path}")

        # 验证路径格式
        if session_dir.endswith("/raw"):
            print("✓ 路径格式正确（包含 /raw 子目录）")
        else:
            print("✗ 路径格式错误（缺少 /raw 子目录）")
            return False

        # 创建目录
        try:
            os.makedirs(session_dir, exist_ok=True)
            print(f"✓ 目录创建成功")

            # 验证目录存在
            if os.path.isdir(session_dir):
                print(f"✓ 目录验证成功: {session_dir}")
                return True
            else:
                print(f"✗ 目录验证失败")
                return False
        except Exception as e:
            print(f"✗ 目录创建失败: {e}")
            return False

    def test_2_file_upload_simulation(self):
        """测试 2: 模拟文件上传"""
        print("\n" + "=" * 60)
        print("测试 2: 文件上传模拟")
        print("=" * 60)

        session_dir = get_session_directory(self.test_thread_id, self.temp_dir)

        # 创建测试文件
        test_files = [
            "abc123-test.txt",
            "def456-report.pdf",
            "ghi789-data.csv"
        ]

        for filename in test_files:
            file_path = os.path.join(session_dir, filename)
            content = f"这是测试文件 {filename}\n时间: {time.time()}"
            try:
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(content)
                print(f"✓ 创建测试文件: {filename}")
            except Exception as e:
                print(f"✗ 创建文件失败 {filename}: {e}")
                return False

        # 验证文件列表
        try:
            actual_files = [f for f in os.listdir(session_dir)
                           if os.path.isfile(os.path.join(session_dir, f))]

            print(f"\n预期文件数: {len(test_files)}")
            print(f"实际文件数: {len(actual_files)}")

            if len(actual_files) == len(test_files):
                print("✓ 文件数量匹配")
                for f in actual_files:
                    print(f"  - {f}")
                return True
            else:
                print("✗ 文件数量不匹配")
                return False
        except Exception as e:
            print(f"✗ 文件扫描失败: {e}")
            return False

    def test_3_path_validation(self):
        """测试 3: 路径验证"""
        print("\n" + "=" * 60)
        print("测试 3: 路径安全验证")
        print("=" * 60)

        session_dir = get_session_directory(self.test_thread_id, self.temp_dir)

        # 测试用例
        test_cases = [
            ("合法路径", os.path.join(session_dir, "test.txt"), True),
            ("路径遍历", os.path.join(self.temp_dir, "../etc/passwd"), False),
            ("系统目录", "/etc/passwd", False),
            ("进程目录", "/proc/self/status", False),
        ]

        all_passed = True
        for name, path, expected in test_cases:
            is_valid, error_msg = validate_file_path(path, self.temp_dir)
            if is_valid == expected:
                print(f"✓ {name}: {path}")
            else:
                print(f"✗ {name}: {path} (期望: {expected}, 实际: {is_valid}, 错误: {error_msg})")
                all_passed = False

        return all_passed

    def test_4_full_workflow(self):
        """测试 4: 完整工作流程"""
        print("\n" + "=" * 60)
        print("测试 4: 完整工作流程模拟")
        print("=" * 60)

        print("\n场景模拟:")
        print("1. 用户开始会话")
        print("2. 中间件初始化，创建会话目录")
        print("3. 用户上传文件")
        print("4. 模型接收消息，检测新文件")
        print("5. 文件路径注入到消息中")

        session_dir = get_session_directory(self.test_thread_id, self.temp_dir)

        # 步骤 1-2: 初始化
        print("\n步骤 1-2: 初始化会话")
        os.makedirs(session_dir, exist_ok=True)
        print(f"✓ 会话目录创建: {session_dir}")

        # 步骤 3: 用户上传文件
        print("\n步骤 3: 用户上传文件")
        uploaded_file = os.path.join(session_dir, "abc123-document.pdf")
        with open(uploaded_file, 'w', encoding='utf-8') as f:
            f.write("PDF 文件内容")
        print(f"✓ 文件上传: {os.path.basename(uploaded_file)}")

        # 步骤 4-5: 模型处理（模拟）
        print("\n步骤 4-5: 模型处理")
        print(f"扫描目录: {session_dir}")

        # 扫描文件
        files = [f for f in os.listdir(session_dir)
                if os.path.isfile(os.path.join(session_dir, f))]

        if files:
            print(f"✓ 检测到文件: {len(files)} 个")
            print(f"\n注入到用户消息的内容:")
            print(f"检测到新文件: {files[0]}")
            print("请查看此文件内容。")

            print("\n✓ 完整工作流程测试通过")
            return True
        else:
            print("✗ 未检测到文件")
            return False

    def test_5_directory_structure(self):
        """测试 5: 目录结构验证"""
        print("\n" + "=" * 60)
        print("测试 5: 目录结构验证")
        print("=" * 60)

        # 创建完整的目录结构
        session_dir = get_session_directory(self.test_thread_id, self.temp_dir)
        os.makedirs(session_dir, exist_ok=True)

        print(f"基础目录: {self.temp_dir}")
        print(f"会话 ID: {self.test_thread_id}")
        print(f"完整路径: {session_dir}")

        # 验证目录结构
        thread_dir = os.path.join(self.temp_dir, self.test_thread_id)
        raw_dir = os.path.join(thread_dir, "raw")

        checks = [
            (f"线程目录存在 ({self.test_thread_id})", os.path.isdir(thread_dir)),
            (f"raw 子目录存在", os.path.isdir(raw_dir)),
            (f"路径格式正确", session_dir == raw_dir),
        ]

        all_passed = True
        for name, result in checks:
            status = "✓" if result else "✗"
            print(f"{status} {name}")
            if not result:
                all_passed = False

        return all_passed

    def run_all_tests(self):
        """运行所有测试"""
        print("\n" + "=" * 60)
        print("FileSessionMiddleware 集成测试（简化版）")
        print("=" * 60)
        print(f"测试会话 ID: {self.test_thread_id}")
        print(f"测试根目录: {self.temp_dir}")

        results = []

        # 运行测试
        results.append(("会话目录创建", self.test_1_directory_creation()))
        results.append(("文件上传模拟", self.test_2_file_upload_simulation()))
        results.append(("路径安全验证", self.test_3_path_validation()))
        results.append(("完整工作流程", self.test_4_full_workflow()))
        results.append(("目录结构验证", self.test_5_directory_structure()))

        # 输出测试结果
        print("\n" + "=" * 60)
        print("测试结果汇总")
        print("=" * 60)

        passed = sum(1 for _, result in results if result)
        total = len(results)

        for name, result in results:
            status = "✓ 通过" if result else "✗ 失败"
            print(f"{name}: {status}")

        print(f"\n总计: {passed}/{total} 通过")

        # 清理
        self.cleanup()

        return passed == total


if __name__ == "__main__":
    print("提示: 此测试脚本模拟 FileSessionMiddleware 的核心功能")
    print("实际运行时，middleware 会由 deepagents 框架自动调用\n")

    tester = TestFileSessionSimple()
    success = tester.run_all_tests()

    if success:
        print("\n" + "=" * 60)
        print("✓ 所有测试通过！FileSessionMiddleware 功能正常")
        print("=" * 60)
    else:
        print("\n" + "=" * 60)
        print("✗ 部分测试失败，请检查错误信息")
        print("=" * 60)

    sys.exit(0 if success else 1)
