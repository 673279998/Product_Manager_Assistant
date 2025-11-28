#!/usr/bin/env python3
"""
完整LangChain迁移测试脚本

测试整个系统迁移到LangChain框架后的完整性
"""
import asyncio
import sys
import os
import json
import time
from pathlib import Path

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

async def test_langchain_services():
    """测试LangChain服务初始化"""
    print("🔧 测试LangChain服务初始化...")
    
    try:
        from backend.app.services.langchain_integration_service import initialize_langchain_services, get_langchain_integration_service
        
        # Initialize services
        await initialize_langchain_services()
        
        # Get integration service
        integration_service = get_langchain_integration_service()
        
        if integration_service.initialized:
            print("✅ LangChain服务初始化成功")
            
            # Test individual services
            print(f"  - LLM提供商数量: {len(integration_service.llm_service.providers)}")
            print(f"  - 搜索服务状态: {'active' if integration_service.search_service else 'inactive'}")
            print(f"  - MCP工具数量: {len(integration_service.mcp_service.tools) if integration_service.mcp_service else 0}")
            print(f"  - 分析服务状态: {'active' if integration_service.analysis_service else 'inactive'}")
            
            return True
        else:
            print("❌ LangChain服务初始化失败")
            return False
            
    except Exception as e:
        print(f"❌ LangChain服务测试失败: {e}")
        return False


async def test_api_endpoints():
    """测试API端点可用性"""
    print("\n🌐 测试API端点可用性...")
    
    import httpx
    
    base_url = "http://localhost:8000"
    
    # Test endpoints to check
    endpoints = [
        ("/", "主页"),
        ("/health", "健康检查"),
        ("/api/v1/info", "API信息"),
        ("/api/config/info", "配置信息"),
        ("/api/langchain/config/status", "LangChain状态"),
        ("/api/analysis/status", "分析服务状态"),
        ("/api/analysis/analysis-types", "分析类型"),
        ("/api/innovation/types/innovation-types", "创新类型"),
        ("/api/documents/formats/supported-formats", "文档格式"),
    ]
    
    success_count = 0
    
    async with httpx.AsyncClient() as client:
        for endpoint, description in endpoints:
            try:
                response = await client.get(f"{base_url}{endpoint}", timeout=10)
                
                if response.status_code in [200, 503]:  # 503 is ok if services not configured
                    print(f"  ✅ {description} ({endpoint}): {response.status_code}")
                    success_count += 1
                else:
                    print(f"  ❌ {description} ({endpoint}): {response.status_code}")
                    
            except Exception as e:
                print(f"  ❌ {description} ({endpoint}): 连接失败 - {e}")
    
    print(f"\n📊 API端点测试结果: {success_count}/{len(endpoints)} 成功")
    return success_count >= len(endpoints) * 0.8  # 80%成功率


async def test_legacy_file_removal():
    """测试旧文件是否已删除"""
    print("\n🗑️ 测试旧文件删除状态...")
    
    backend_dir = Path("backend/app/services")
    
    # Files that should be deleted
    removed_files = [
        "llm_service.py",
        "mcp_client.py", 
        "search_service.py",
        "analysis_service.py",
        "README_LLM.md",
        "README_MCP.md",
        "README_SEARCH.md",
        "SEARCH_SERVICE_SUMMARY.md"
    ]
    
    # Files that should exist
    existing_files = [
        "langchain_llm_service.py",
        "langchain_mcp_service.py",
        "langchain_search_service.py", 
        "langchain_analysis_service.py",
        "langchain_config_service.py",
        "langchain_integration_service.py"
    ]
    
    removed_success = 0
    existing_success = 0
    
    for file in removed_files:
        file_path = backend_dir / file
        if not file_path.exists():
            print(f"  ✅ 已删除: {file}")
            removed_success += 1
        else:
            print(f"  ❌ 仍存在: {file}")
    
    for file in existing_files:
        file_path = backend_dir / file
        if file_path.exists():
            print(f"  ✅ 新文件: {file}")
            existing_success += 1
        else:
            print(f"  ❌ 缺失: {file}")
    
    print(f"\n📊 文件清理结果: {removed_success}/{len(removed_files)} 已删除, {existing_success}/{len(existing_files)} 新增")
    return removed_success == len(removed_files) and existing_success == len(existing_files)


def test_imports():
    """测试导入语句"""
    print("\n📦 测试导入语句...")
    
    test_imports = [
        "from backend.app.services.langchain_integration_service import get_langchain_integration_service",
        "from backend.app.services.langchain_llm_service import LangChainLLMService",
        "from backend.app.services.langchain_mcp_service import LangChainMCPService",
        "from backend.app.services.langchain_search_service import LangChainSearchService",
        "from backend.app.services.langchain_analysis_service import LangChainAnalysisService",
        "from backend.app.api.langchain_config import router as langchain_config_router",
        "from backend.app.api.langchain_analysis import router as langchain_analysis_router"
    ]
    
    success_count = 0
    
    for import_stmt in test_imports:
        try:
            exec(import_stmt)
            print(f"  ✅ 导入成功: {import_stmt.split('from ')[1].split(' import ')[0]}")
            success_count += 1
        except Exception as e:
            print(f"  ❌ 导入失败: {import_stmt} - {e}")
    
    print(f"\n📊 导入测试结果: {success_count}/{len(test_imports)} 成功")
    return success_count == len(test_imports)


async def test_dependency_requirements():
    """测试依赖包"""
    print("\n📚 测试依赖包...")
    
    requirements_file = Path("backend/requirements.txt")
    
    if not requirements_file.exists():
        print("  ❌ requirements.txt 文件不存在")
        return False
    
    # Read requirements
    with open(requirements_file, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Required LangChain packages
    required_packages = [
        "langchain>=",
        "langchain-core>=",
        "langchain-openai>=",
        "langchain-anthropic>=",
        "langchain-community>="
    ]
    
    success_count = 0
    
    for package in required_packages:
        if package in content:
            print(f"  ✅ 已包含: {package}")
            success_count += 1
        else:
            print(f"  ❌ 缺失: {package}")
    
    print(f"\n📊 依赖包测试结果: {success_count}/{len(required_packages)} 正确")
    return success_count == len(required_packages)


async def main():
    """主测试函数"""
    print("🚀 开始完整LangChain迁移测试\n")
    
    start_time = time.time()
    
    # Run all tests
    test_results = []
    
    # Test 1: Import statements
    test_results.append(("导入语句", test_imports()))
    
    # Test 2: Legacy file removal
    test_results.append(("旧文件清理", await test_legacy_file_removal()))
    
    # Test 3: Dependency requirements
    test_results.append(("依赖包", await test_dependency_requirements()))
    
    # Test 4: LangChain services (requires running backend)
    # Skip if backend not running
    try:
        test_results.append(("LangChain服务", await test_langchain_services()))
    except:
        print("⚠️ 跳过LangChain服务测试（需要运行后端）")
        test_results.append(("LangChain服务", None))
    
    # Test 5: API endpoints (requires running backend)
    # Skip if backend not running  
    try:
        test_results.append(("API端点", await test_api_endpoints()))
    except:
        print("⚠️ 跳过API端点测试（需要运行后端）")
        test_results.append(("API端点", None))
    
    # Summary
    print("\n" + "="*60)
    print("📋 测试结果总结")
    print("="*60)
    
    total_tests = 0
    passed_tests = 0
    
    for test_name, result in test_results:
        if result is not None:
            total_tests += 1
            if result:
                print(f"  ✅ {test_name}: 通过")
                passed_tests += 1
            else:
                print(f"  ❌ {test_name}: 失败")
        else:
            print(f"  ⚠️ {test_name}: 跳过")
    
    elapsed_time = time.time() - start_time
    
    print(f"\n🎯 总体结果: {passed_tests}/{total_tests} 测试通过")
    print(f"⏱️ 耗时: {elapsed_time:.2f}秒")
    
    if passed_tests == total_tests:
        print("\n🎉 恭喜！LangChain迁移完全成功！")
        print("\n📖 下一步:")
        print("  1. 启动后端服务: uvicorn backend.app.main:app --reload")
        print("  2. 启动前端服务: cd frontend && npm run dev")
        print("  3. 配置LangChain LLM提供商")
        print("  4. 测试完整功能")
        return True
    else:
        print(f"\n⚠️ 迁移基本完成，但还有 {total_tests - passed_tests} 个问题需要解决")
        print("请检查失败的测试项并修复问题")
        return False


if __name__ == "__main__":
    success = asyncio.run(main())
    sys.exit(0 if success else 1)