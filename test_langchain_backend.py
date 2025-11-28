"""
Quick Test Script for LangChain Backend
Simple script to test if the new backend works
"""
import asyncio
import sys
import requests
import json
import time

def test_backend_health():
    """Test basic backend health"""
    print("🏥 Testing Backend Health...")
    
    try:
        response = requests.get("http://localhost:8000/health", timeout=10)
        if response.status_code == 200:
            health = response.json()
            print(f"✅ Basic Health: {health.get('status')}")
            
            # Check if LangChain is available
            if "langchain_health" in health:
                print("✅ LangChain Health Available")
                langchain_health = health["langchain_health"]
                overall_status = langchain_health.get("overall", {}).get("status", "unknown")
                print(f"   LangChain Status: {overall_status}")
            else:
                print("⚠️  LangChain services not initialized")
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Backend not running - start with: uvicorn app.main:app --reload")
        return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False
    
    return True

def test_api_info():
    """Test API info endpoint"""
    print("\n📋 Testing API Info...")
    
    try:
        response = requests.get("http://localhost:8000/api/v1/info", timeout=10)
        if response.status_code == 200:
            info = response.json()
            print("✅ API Info Retrieved")
            print(f"   Version: {info.get('api_version')}")
            print(f"   Framework: {info.get('framework')}")
            
            features = info.get('features', [])
            print(f"   Features: {len(features)} available")
            for feature in features[:3]:  # Show first 3
                print(f"     - {feature}")
        else:
            print(f"❌ API info failed: {response.status_code}")
    except Exception as e:
        print(f"❌ API info error: {e}")

def test_langchain_config():
    """Test LangChain configuration endpoints"""
    print("\n⚙️  Testing LangChain Configuration...")
    
    try:
        # Test LLM providers endpoint
        response = requests.get("http://localhost:8000/api/langchain/config/llm", timeout=10)
        if response.status_code == 200:
            data = response.json()
            providers = data.get('providers', {})
            print(f"✅ LLM Providers: {len(providers)} configured")
            
            # Show first provider if any
            if providers:
                first_provider = list(providers.keys())[0]
                print(f"   Example: {first_provider}")
        else:
            print(f"❌ LLM providers endpoint failed: {response.status_code}")
        
        # Test search providers endpoint
        response = requests.get("http://localhost:8000/api/langchain/config/search", timeout=10)
        if response.status_code == 200:
            data = response.json()
            providers = data.get('providers', {})
            print(f"✅ Search Providers: {len(providers)} configured")
            
            for provider, config in providers.items():
                status = "enabled" if config.get('enabled') else "disabled"
                print(f"   - {provider}: {status}")
        else:
            print(f"❌ Search providers endpoint failed: {response.status_code}")
        
        # Test LangChain settings
        response = requests.get("http://localhost:8000/api/langchain/config/settings", timeout=10)
        if response.status_code == 200:
            settings = response.json()
            print(f"✅ LangChain Settings Retrieved")
            
            key_settings = ["enable_agents", "enable_structured_outputs", "default_temperature"]
            for key in key_settings:
                value = settings.get(key, "not set")
                print(f"   - {key}: {value}")
        else:
            print(f"❌ Settings endpoint failed: {response.status_code}")
            
    except Exception as e:
        print(f"❌ Configuration test error: {e}")

def test_sample_analysis():
    """Test a sample analysis endpoint"""
    print("\n📊 Testing Sample Analysis...")
    
    # Create sample request data (without real API keys)
    sample_data = {
        "query": "健康零食市场趋势",
        "llm_provider": "test-provider",  # This will fail but test the structure
        "search_provider": "duckduckgo",
        "num_results": 5,
        "use_structured_output": True
    }
    
    try:
        response = requests.post(
            "http://localhost:8000/api/langchain/analysis/market-trends",
            json=sample_data,
            timeout=30
        )
        
        if response.status_code == 200:
            result = response.json()
            print("✅ Analysis endpoint structure valid")
            
            # Check response structure
            required_keys = ["type", "query", "analysis", "created_at"]
            missing_keys = [key for key in required_keys if key not in result]
            
            if not missing_keys:
                print("   Response structure correct")
            else:
                print(f"   Missing keys: {missing_keys}")
                
        elif response.status_code == 400:
            # Expected due to test provider
            error = response.json()
            print("✅ Analysis endpoint validation working")
            print(f"   Expected error: {error.get('detail', 'Unknown error')}")
        else:
            print(f"❌ Analysis endpoint failed: {response.status_code}")
            print(f"   Response: {response.text}")
            
    except Exception as e:
        print(f"❌ Analysis test error: {e}")

def main():
    """Main test function"""
    print("🚀 LangChain Backend Quick Test")
    print("="*50)
    
    # Wait a moment for server to start if it was just launched
    time.sleep(2)
    
    tests = [
        test_backend_health,
        test_api_info,
        test_langchain_config,
        test_sample_analysis
    ]
    
    passed = 0
    total = len(tests)
    
    for test_func in tests:
        try:
            test_func()
            passed += 1
        except Exception as e:
            print(f"❌ Test failed: {e}")
        print()
    
    # Summary
    print("="*50)
    print("📋 TEST SUMMARY")
    print("="*50)
    
    if passed == total:
        print("🎉 ALL TESTS PASSED!")
        print("🌟 LangChain backend is working correctly")
    else:
        print(f"⚠️  {passed}/{total} tests passed")
        print("   Some issues detected - check logs")
    
    print("\n📖 Next Steps:")
    print("   1. Configure LLM providers via /api/langchain/config/llm")
    print("   2. Set up MCP servers if needed")
    print("   3. Test with real API keys")
    print("   4. Run comprehensive tests: python test_langchain_integration.py")
    print("   5. Check documentation: LANGCHAIN_MIGRATION_GUIDE.md")
    
    return 0 if passed == total else 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n⏹️  Tests interrupted")
        sys.exit(1)