#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
测试后端服务状态和MCP API端点
"""

import requests
import json
import sys

def test_backend():
    print("=== 测试后端服务状态 ===")
    
    try:
        # Test backend health check
        response = requests.get('http://localhost:8000/health', timeout=5)
        if response.status_code == 200:
            print('✅ 后端服务正常运行')
            print('健康检查响应:', json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print(f'❌ 后端服务异常: {response.status_code}')
    except requests.exceptions.RequestException as e:
        print(f'❌ 无法连接后端服务: {e}')
        print('请确保后端服务正在运行在 http://localhost:8000')
        return False
    
    print("\n=== 测试MCP API端点 ===")
    
    try:
        # Test MCP API endpoint
        response = requests.get('http://localhost:8000/api/config/mcp', timeout=5)
        print(f'MCP GET API 状态码: {response.status_code}')
        
        if response.status_code == 404:
            print('❌ 确认404错误 - API端点不可用')
            print('响应内容:', response.text)
            return False
        elif response.status_code == 200:
            print('✅ MCP API端点正常')
            print('响应内容:', json.dumps(response.json(), indent=2, ensure_ascii=False))
        else:
            print(f'⚠️  意外状态码: {response.status_code}')
            print('响应内容:', response.text)
            
    except requests.exceptions.RequestException as e:
        print(f'❌ API测试失败: {e}')
        return False
    
    return True

if __name__ == "__main__":
    success = test_backend()
    sys.exit(0 if success else 1)