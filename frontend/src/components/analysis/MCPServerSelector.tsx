/**
 * MCP Server Selector Component
 * Allows users to select which MCP servers to use for search
 */
import React from 'react'
import type { MCPServer } from '../../types/config'

interface MCPServerSelectorProps {
  servers: MCPServer[]
  selectedServers: string[]
  onChange: (servers: string[]) => void
  disabled?: boolean
  searchProvider: string
}

export const MCPServerSelector: React.FC<MCPServerSelectorProps> = ({
  servers,
  selectedServers,
  onChange,
  disabled = false,
  searchProvider
}) => {
  // Only show when MCP is selected as search provider
  if (searchProvider !== 'mcp') {
    return null
  }

  // Use all servers (no enabled filter since backend API doesn't return that field)
  const enabledServers = servers

  if (enabledServers.length === 0) {
    return (
      <div className="text-sm text-gray-500 italic">
        没有可用的MCP服务器。请在设置中配置MCP服务器。
      </div>
    )
  }

  const handleToggle = (serverName: string) => {
    if (selectedServers.includes(serverName)) {
      onChange(selectedServers.filter(s => s !== serverName))
    } else {
      onChange([...selectedServers, serverName])
    }
  }

  const handleSelectAll = () => {
    onChange(enabledServers.map(s => s.server_name))
  }

  const handleSelectNone = () => {
    onChange([])
  }

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <label className="block text-sm font-medium text-gray-700">
          选择MCP服务器
        </label>
        <div className="space-x-2">
          <button
            type="button"
            onClick={handleSelectAll}
            disabled={disabled}
            className="text-xs text-blue-600 hover:text-blue-800 disabled:text-gray-400"
          >
            全选
          </button>
          <button
            type="button"
            onClick={handleSelectNone}
            disabled={disabled}
            className="text-xs text-blue-600 hover:text-blue-800 disabled:text-gray-400"
          >
            清空
          </button>
        </div>
      </div>
      
      <div className="space-y-2 border border-gray-200 rounded-md p-3 max-h-40 overflow-y-auto">
        {enabledServers.map((server) => (
          <label
            key={server.server_name}
            className="flex items-center space-x-2 cursor-pointer hover:bg-gray-50 p-1 rounded"
          >
            <input
              type="checkbox"
              checked={selectedServers.includes(server.server_name)}
              onChange={() => handleToggle(server.server_name)}
              disabled={disabled}
              className="rounded border-gray-300 text-blue-600 focus:ring-blue-500"
            />
            <span className="text-sm text-gray-700">{server.server_name}</span>
          </label>
        ))}
      </div>
      
      <p className="text-xs text-gray-500">
        {selectedServers.length === 0
          ? '未选择服务器时将使用所有可用的MCP服务器'
          : `已选择 ${selectedServers.length} 个服务器`}
      </p>
    </div>
  )
}
