"""
batch_fetch_html.py - 批量获取网页HTML工具

功能：
- 从TXT文件读取网址列表（每行一个网址）
- 批量获取所有网页的HTML内容
- 自动创建output文件夹
- 使用URL的域名作为文件名
- 显示进度和错误处理

依赖：
- requests
"""

import os
import sys
from urllib.parse import urlparse
from typing import List
import requests

# 导入原有的fetch_html函数
from fetch_html import fetch_html


def read_urls_from_file(file_path: str) -> List[str]:
    """
    从TXT文件中读取网址列表

    Args:
        file_path: TXT文件路径

    Returns:
        List[str]: 网址列表
    """
    urls = []
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                # 去除空白字符和注释
                url = line.strip()
                # 跳过空行和注释行（#开头）
                if url and not url.startswith('#'):
                    urls.append(url)
        print(f"[OK] 从 {file_path} 读取到 {len(urls)} 个网址")
        return urls
    except FileNotFoundError:
        print(f"[ERROR] 文件不存在: {file_path}")
        raise
    except Exception as e:
        print(f"[ERROR] 读取文件失败: {e}")
        raise


def get_filename_from_url(url: str) -> str:
    """
    从URL中生成文件名

    Args:
        url: 网址

    Returns:
        str: 文件名（例如：example.com.html）
    """
    try:
        # 解析URL
        parsed = urlparse(url)
        # 获取域名（去掉www.前缀）
        domain = parsed.netloc.replace('www.', '')
        # 替换特殊字符
        domain = domain.replace('.', '_')
        # 返回文件名
        return f"{domain}.html"
    except Exception:
        # 如果解析失败，使用URL的哈希值
        import hashlib
        url_hash = hashlib.md5(url.encode()).hexdigest()[:8]
        return f"page_{url_hash}.html"


def batch_fetch_html(
    input_file: str,
    output_dir: str = "output",
    continue_on_error: bool = True
) -> dict:
    """
    批量获取网页HTML内容

    Args:
        input_file: 包含网址列表的TXT文件路径
        output_dir: 输出目录（默认：output）
        continue_on_error: 遇到错误是否继续（默认：True）

    Returns:
        dict: 处理结果统计
    """
    # 读取网址列表
    urls = read_urls_from_file(input_file)

    if not urls:
        print("[ERROR] 没有找到有效的网址")
        return {"total": 0, "success": 0, "failed": 0}

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)
    print(f"[OK] 输出目录: {output_dir}")
    print()

    # 统计信息
    stats = {"total": len(urls), "success": 0, "failed": 0, "errors": []}

    # 批量处理
    print("=" * 60)
    print("开始批量获取HTML...")
    print("=" * 60)
    print()

    for i, url in enumerate(urls, 1):
        # 显示进度
        print(f"[{i}/{len(urls)}] 正在处理: {url}")

        try:
            # 生成文件名
            filename = get_filename_from_url(url)
            output_path = os.path.join(output_dir, filename)

            # 获取HTML
            html = fetch_html(url, save_path=output_path)
            stats["success"] += 1

            print(f"[OK] 保存成功: {filename}")
            print()

        except Exception as e:
            stats["failed"] += 1
            error_msg = f"{url} - {str(e)}"
            stats["errors"].append(error_msg)
            print(f"[ERROR] 获取失败: {e}")

            # 如果不继续处理，则退出
            if not continue_on_error:
                print("[INFO] 遇到错误，停止处理")
                break

            print()

    # 显示统计信息
    print("=" * 60)
    print("批量处理完成！")
    print("=" * 60)
    print(f"总计: {stats['total']} 个网址")
    print(f"成功: {stats['success']} 个")
    print(f"失败: {stats['failed']} 个")

    # 显示错误详情
    if stats["errors"]:
        print()
        print("失败的网址:")
        for error in stats["errors"]:
            print(f"  - {error}")

    print()
    print(f"所有HTML文件已保存到: {output_dir}")
    print("=" * 60)

    return stats


def main():
    """命令行入口"""
    if len(sys.argv) < 2:
        print("用法: python batch_fetch_html.py <网址列表.txt> [输出目录] [--stop-on-error]")
        print()
        print("参数:")
        print("  网址列表.txt      必填  包含网址列表的TXT文件（每行一个网址）")
        print("  输出目录          可选  输出目录（默认：output）")
        print("  --stop-on-error   可选  遇到错误时停止处理（默认：继续处理）")
        print()
        print("示例:")
        print("  python batch_fetch_html.py urls.txt")
        print("  python batch_fetch_html.py urls.txt output")
        print("  python batch_fetch_html.py urls.txt output --stop-on-error")
        print()
        print("TXT文件格式:")
        print("  https://example.com")
        print("  https://www.baidu.com")
        print("  https://github.com")
        print("  # 这是注释，会被忽略")
        print()
        sys.exit(1)

    # 解析参数
    input_file = sys.argv[1]
    output_dir = "output"
    continue_on_error = True

    for arg in sys.argv[2:]:
        if arg == "--stop-on-error":
            continue_on_error = False
        else:
            output_dir = arg

    try:
        # 执行批量获取
        batch_fetch_html(input_file, output_dir, continue_on_error)
    except Exception:
        sys.exit(1)


if __name__ == "__main__":
    main()
