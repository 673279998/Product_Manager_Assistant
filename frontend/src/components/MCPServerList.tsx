import React, { useState } from 'react'
import { Button } from './Button'
import type { MCPServer, MCPToolInfo } from '../types/config'

interface MCPServerListProps {
  servers: MCPServer[]
  tools: MCPToolInfo[]
  onEdit: (serverName: string) => void
  onDelete: (serverName: string) => void
  onTest: (serverName: string) => Promise<void>
}

export const MCPServerList: React.FC<MCPServerListProps> = ({
  servers,
  tools,
  onEdit,
  onDelete,
  onTest
}) => {
  const [testingServer, setTestingServer] = useState<string | null>(null)

  const handleTest = async (serverName: string) => {
    setTestingServer(serverName)
    try {
      await onTest(serverName)
    } finally {
      setTestingServer(null)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'connected':
        return 'bg-green-100 text-green-800'
      case 'disconnected':
        return 'bg-gray-100 text-gray-800'
      case 'failed':
        return 'bg-red-100 text-red-800'
      case 'timeout':
        return 'bg-yellow-100 text-yellow-800'
      default:
        return 'bg-gray-100 text-gray-800'
    }
  }

  const getStatusText = (status: string) => {
    switch (status) {
      case 'connected':
        return '已连接'
      case 'disconnected':
        return '未连接'
      case 'failed':
        return '连接失败'
      case 'timeout':
        return '连接超时'
      default:
        return '未知'
    }
  }

  const getServerTools = (serverName: string) => {
    return tools.filter(tool => tool.server === serverName)
  }

  if (servers.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        <p>暂无配置的MCP服务器</p>
        <p className="text-sm mt-2">点击上方"添加服务器"按钮开始配置</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {servers.map((server) => {
        const serverTools = getServerTools(server.server_name)
        return (
          <div
            key={server.server_name}
            className="border border-gray-200 rounded-lg p-4 hover:border-gray-300 transition-colors"
          >
            <div className="flex items-start justify-between mb-3">
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-2">
                  <h3 className="text-lg font-semibold text-gray-900">
                    {server.server_name}
                  </h3>
                  <span className={`px-2 py-0.5 text-xs font-medium rounded ${getStatusColor(server.status)}`}>
                    {getStatusText(server.status)}
                  </span>
                </div>

                <div className="space-y-1 text-sm text-gray-600">
                  <div>
                    <span className="font-medium">命令:</span> {server.command || '无'}
                  </div>
                  <div>
                    <span className="font-medium">参数:</span>{' '}
                    <code className="bg-gray-100 px-2 py-0.5 rounded text-xs">
                      {(server.args || []).join(' ')}
                    </code>
                  </div>
                </div>
              </div>

              <div className="flex flex-col gap-2 ml-4">
                <Button
                  size="sm"
                  variant="secondary"
                  onClick={() => handleTest(server.server_name)}
                  loading={testingServer === server.server_name}
                >
                  测试连接
                </Button>
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => onEdit(server.server_name)}
                >
                  编辑
                </Button>
                <Button
                  size="sm"
                  variant="danger"
                  onClick={() => onDelete(server.server_name)}
                >
                  删除
                </Button>
              </div>
            </div>

            {serverTools.length > 0 && (
              <div className="mt-3 pt-3 border-t border-gray-200">
                <h4 className="text-sm font-medium text-gray-700 mb-2">
                  可用工具 ({serverTools.length})
                </h4>
                <div className="space-y-2">
                  {serverTools.map((tool) => (
                    <div
                      key={tool.name}
                      className="bg-gray-50 rounded p-2 text-sm"
                    >
                      <div className="font-medium text-gray-900">{tool.name}</div>
                      {tool.description && (
                        <div className="text-gray-600 text-xs mt-1">
                          {tool.description}
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )
      })}
    </div>
  )
}
