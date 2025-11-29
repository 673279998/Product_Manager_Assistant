#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
全面测试MCP相关API端点
"""
import requests
import json

BASE_URL = "http://localhost:8001"

def test_api_endpoint(method, endpoint, data=None, description=""):
    """测试API端点"""
    url = f"{BASE_URL}{endpoint}"
    headers = {"Content-Type": "application/json"}
    
    print(f"\n🧪 {description}")
    print(f"请求: {method.upper()} {endpoint}")
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=headers)
        elif method.upper() == "POST":
            response = requests.post(url, json=data, headers=headers)
        elif method.upper() == "PUT":
            response = requests.put(url, json=data, headers=headers)
        elif method.upper() == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            print(f"❌ 不支持的HTTP方法: {method}")
            return False
            
        print(f"响应状态码: {response.status_code}")
        
        try:
            response_data = response.json()
            print(f"响应内容: {json.dumps(response_data, indent=2, ensure_ascii=False)}")
        except:
            print(f"响应内容: {response.text}")
        
        if response.status_code < 400:
            print("✅ 成功")
            return True
        else:
            print("❌ 失败")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ 网络错误: {e}")
        return False
    except Exception as e:
        print(f"❌ 未知错误: {e}")
        return False

def main():
    """主测试函数"""
    print("🚀 开始测试MCP相关API端点")
    print("="*50)
    
    # 测试结果统计
    test_results = []
    
    # 1. 测试健康检查
    test_results.append(test_api_endpoint("GET", "/health", description="健康检查"))
    
    # 2. 测试MCP配置获取
    test_results.append(test_api_endpoint("GET", "/api/config/mcp", description="获取MCP服务器列表"))
    
    # 3. 测试MCP工具获取
    test_results.append(test_api_endpoint("GET", "/api/config/mcp/tools", description="获取MCP工具列表"))
    
    # 4. 测试MCP服务器创建
    test_data = {
        "server_name": "test-server",
        "command": "uvx",
        "args": ["-m", "mcp_server_stdio"],
        "env": {},
        "enabled": True
    }
    test_results.append(test_api_endpoint("POST", "/api/config/mcp", test_data, description="创建MCP服务器"))
    
    # 5. 测试MCP批量更新（新增的端点）
    batch_test_data = {
        "mcpServers": {
            "test-server-2": {
                "command": "uvx",
                "args": ["-m", "mcp_server_stdio"],
                "env": {},
                "enabled": True
            }
        }
    }
    test_results.append(test_api_endpoint("POST", "/api/config/mcp/batch", batch_test_data, description="批量更新MCP服务器"))
    
    # 6. 测试MCP服务器删除
    test_results.append(test_api_endpoint("DELETE", "/api/config/mcp/test-server", description="删除MCP服务器"))
    
    # 输出测试结果摘要
    print("\n" + "="*50)
    print("📊 测试结果摘要")
    print("="*50)
    
    passed = sum(test_results)
    total = len(test_results)
    
    print(f"总测试数: {total}")
    print(f"通过: {passed}")
    print(f"失败: {total - passed}")
    print(f"成功率: {passed/total*100:.1f}%")
    
    if passed == total:
        print("\n🎉 所有测试通过！")
        return True
    else:
        print(f"\n⚠️  {total - passed} 个测试失败")
        return False

if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)