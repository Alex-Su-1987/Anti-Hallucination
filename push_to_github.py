#!/usr/bin/env python
"""
使用GitHub API创建仓库并推送代码
"""
import requests
import json
import os
import subprocess
import sys

GITHUB_TOKEN = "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"
REPO_NAME = "Anti-Hallucination"
REPO_DESCRIPTION = "Local AI Version Manager - Desktop application for managing AI-generated content versions"
USER_EMAIL = "1539025217@qq.com"

def create_github_repo():
    """通过GitHub API创建仓库"""
    print("正在创建GitHub仓库...")
    
    headers = {
        "Authorization": f"token {GITHUB_TOKEN}",
        "Accept": "application/vnd.github.v3+json"
    }
    
    data = {
        "name": REPO_NAME,
        "description": REPO_DESCRIPTION,
        "private": False,
        "auto_init": False  # 不自动初始化，因为我们已经有了文件
    }
    
    try:
        response = requests.post(
            "https://api.github.com/user/repos",
            headers=headers,
            json=data,
            timeout=30
        )
        
        if response.status_code == 201:
            repo_info = response.json()
            print(f"✓ 仓库创建成功: {repo_info['html_url']}")
            return repo_info["ssh_url"], repo_info["clone_url"]
        elif response.status_code == 422:
            print("检测：仓库可能已存在，尝试获取现有仓库信息...")
            # 尝试获取现有仓库
            get_response = requests.get(
                f"https://api.github.com/repos/1539025217/{REPO_NAME}",
                headers=headers,
                timeout=30
            )
            if get_response.status_code == 200:
                repo_info = get_response.json()
                print(f"✓ 使用现有仓库: {repo_info['html_url']}")
                return repo_info["ssh_url"], repo_info["clone_url"]
            else:
                print(f"错误: 无法获取仓库信息 ({get_response.status_code})")
                return None, None
        else:
            print(f"错误: 创建仓库失败 ({response.status_code})")
            print(f"响应: {response.text}")
            return None, None
            
    except Exception as e:
        print(f"创建仓库时出错: {e}")
        return None, None

def push_to_github(repo_url):
    """使用Git命令推送到GitHub"""
    print("\n正在配置Git并推送代码...")
    
    # 设置用户信息
    subprocess.run(["git", "config", "user.email", USER_EMAIL], check=True)
    subprocess.run(["git", "config", "user.name", "Anti-Hallucination-User"], check=True)
    
    # 检查当前状态
    result = subprocess.run(["git", "status"], capture_output=True, text=True)
    print("当前Git状态:")
    print(result.stdout)
    
    # 添加远程仓库（如果还没有）
    result = subprocess.run(["git", "remote", "-v"], capture_output=True, text=True)
    if "origin" not in result.stdout:
        print(f"添加远程仓库: {repo_url}")
        subprocess.run(["git", "remote", "add", "origin", repo_url], check=True)
    else:
        print("远程仓库已存在，更新URL...")
        subprocess.run(["git", "remote", "set-url", "origin", repo_url], check=True)
    
    # 重命名分支为main（如果还是master）
    result = subprocess.run(["git", "branch", "--show-current"], capture_output=True, text=True)
    current_branch = result.stdout.strip()
    if current_branch == "master":
        print("重命名分支 master -> main")
        subprocess.run(["git", "branch", "-M", "main"], check=True)
    
    # 推送代码（使用令牌认证）
    print("推送代码到GitHub...")
    
    # 修改远程URL包含令牌
    auth_repo_url = repo_url.replace("https://", f"https://x-access-token:{GITHUB_TOKEN}@")
    subprocess.run(["git", "remote", "set-url", "origin", auth_repo_url], check=True)
    
    try:
        result = subprocess.run(
            ["git", "push", "-u", "origin", "main"], 
            capture_output=True, 
            text=True,
            timeout=60
        )
        
        if result.returncode == 0:
            print("✓ 代码推送成功！")
            return True
        else:
            print(f"推送失败: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"推送时出错: {e}")
        return False

def main():
    print("=" * 60)
    print("开始GitHub上传流程")
    print("=" * 60)
    
    # 1. 创建或获取仓库
    ssh_url, https_url = create_github_repo()
    
    if not https_url:
        print("\n尝试手动设置远程仓库...")
        # 假设仓库名称为 Anti-Hallucination
        https_url = "https://github.com/1539025217/Anti-Hallucination.git"
        print(f"使用默认URL: {https_url}")
    
    # 2. 推送到GitHub
    if push_to_github(https_url):
        print("\n" + "=" * 60)
        print("上传完成！")
        print("=" * 60)
        print(f"\n您的仓库地址: {https_url.replace('.git', '')}")
        print(f"项目已成功上传到GitHub！")
    else:
        print("\n上传失败，尝试备选方案...")
        
        # 备选方案：使用命令行工具
        print("\n备选方案：手动命令（请复制执行）：")
        print(f"\n1. 设置远程仓库:")
        print(f'   git remote add origin {https_url}')
        print(f'\n2. 重命名分支:')
        print('   git branch -M main')
        print(f'\n3. 推送代码:')
        print(f'   git push -u origin main')
        print('\n提示：Git可能会要求输入用户名和密码，')
        print('      用户名：1539025217@qq.com')
        print('      密码：使用GitHub令牌（ghp_nkl...）')

if __name__ == "__main__":
    # 切换到项目目录
    os.chdir("C:\\Users\\35738\\Desktop\\Anti-Hallucination")
    main()