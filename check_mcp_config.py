#!/usr/bin/env python3
"""
检查MCP服务器配置状态
"""
import requests
import json

def check_mcp_servers():
    """检查MCP服务器配置"""
    try:
        print("=== 检查MCP服务器配置状态 ===")
        
        # 检查MCP服务器配置
        resp = requests.get('http://localhost:8001/api/config/mcp')
        print(f"MCP服务器端点状态: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            print("当前MCP服务器配置:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print(f"错误: {resp.text}")
            
        # 检查MCP工具配置
        print("\n=== 检查MCP工具配置 ===")
        resp = requests.get('http://localhost:8001/api/config/mcp/tools')
        print(f"MCP工具端点状态: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            print("当前MCP工具配置:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print(f"错误: {resp.text}")
            
        # 检查可用工具列表
        print("\n=== 检查可用工具列表 ===")
        resp = requests.get('http://localhost:8001/api/tools')
        print(f"工具列表端点状态: {resp.status_code}")
        
        if resp.status_code == 200:
            data = resp.json()
            print("可用工具:")
            print(json.dumps(data, indent=2, ensure_ascii=False))
        else:
            print(f"错误: {resp.text}")
            
    except Exception as e:
        print(f"连接错误: {str(e)}")

if __name__ == "__main__":
    check_mcp_servers()