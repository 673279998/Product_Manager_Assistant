#!/usr/bin/env python3
"""
检查FastAPI应用中与MCP相关的路由
"""

print('检查Python导入...')
try:
    from backend.app.main import app
    print('✅ FastAPI app import successful')
    print('📍 Available MCP-related routes:')
    
    mcp_routes = []
    for route in app.routes:
        if hasattr(route, 'path') and 'mcp' in route.path.lower():
            methods = getattr(route, 'methods', ['GET'])
            mcp_routes.append(f'  {list(methods)[0]} {route.path}')
    
    if mcp_routes:
        for route in mcp_routes:
            print(route)
    else:
        print('❌ No MCP routes found!')
        
    print(f'\n📊 Total routes: {len([r for r in app.routes if hasattr(r, "path")])}')
    
except Exception as e:
    print(f'❌ Error: {e}')
    import traceback
    traceback.print_exc()