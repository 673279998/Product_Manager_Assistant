import React, { useState } from 'react'
import { Input } from './Input'
import { Select } from './Select'
import { Button } from './Button'
import { Modal } from './Modal'
import type { MCPServerConfig } from '../types/config'

interface MCPServerFormProps {
  isOpen: boolean
  onClose: () => void
  onSubmit: (serverName: string, config: MCPServerConfig) => void
  serverName?: string
  config?: MCPServerConfig
  mode: 'add' | 'edit'
}

export const MCPServerForm: React.FC<MCPServerFormProps> = ({
  isOpen,
  onClose,
  onSubmit,
  serverName: initialServerName,
  config: initialConfig,
  mode
}) => {
  const [serverName, setServerName] = useState(initialServerName || '')
  const [command, setCommand] = useState<string>(initialConfig?.command || 'python')
  const [args, setArgs] = useState(initialConfig?.args.join(' ') || '')
  const [envVars, setEnvVars] = useState(
    initialConfig?.env ? Object.entries(initialConfig.env).map(([key, value]) => ({ key, value })) : []
  )
  const [errors, setErrors] = useState<Record<string, string>>({})

  const handleAddEnvVar = () => {
    setEnvVars([...envVars, { key: '', value: '' }])
  }

  const handleRemoveEnvVar = (index: number) => {
    setEnvVars(envVars.filter((_, i) => i !== index))
  }

  const handleEnvVarChange = (index: number, field: 'key' | 'value', value: string) => {
    const newEnvVars = [...envVars]
    newEnvVars[index][field] = value
    setEnvVars(newEnvVars)
  }

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {}

    if (!serverName.trim()) {
      newErrors.serverName = '服务器名称不能为空'
    }
    if (!args.trim()) {
      newErrors.args = '命令参数不能为空'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleSubmit = () => {
    if (!validate()) return

    const env: Record<string, string> = {}
    envVars.forEach(({ key, value }) => {
      if (key.trim()) {
        env[key.trim()] = value
      }
    })

    const config: MCPServerConfig = {
      command,
      args: args.split(' ').filter(arg => arg.trim()),
      env,
      values: {}
    }

    onSubmit(serverName.trim(), config)
    onClose()
  }

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={mode === 'add' ? '添加MCP服务器' : '编辑MCP服务器'}
      size="lg"
      footer={
        <>
          <Button variant="ghost" onClick={onClose}>
            取消
          </Button>
          <Button variant="primary" onClick={handleSubmit}>
            {mode === 'add' ? '添加' : '保存'}
          </Button>
        </>
      }
    >
      <div className="space-y-4">
        <Input
          label="服务器名称"
          value={serverName}
          onChange={(e) => setServerName(e.target.value)}
          error={errors.serverName}
          placeholder="例如: brave-search, searxng-simple-mcp"
          disabled={mode === 'edit'}
          helperText={mode === 'edit' ? '服务器名称不可修改' : ''}
        />

        <Select
          label="命令类型"
          value={command}
          onChange={(e) => setCommand(e.target.value)}
          options={[
            { value: 'python', label: 'python (Python脚本)' },
            { value: 'node', label: 'node (Node.js脚本)' },
            { value: 'npx', label: 'npx (Node.js包)' },
            { value: 'uvx', label: 'uvx (Python包)' },
            { value: 'bash', label: 'bash (Bash脚本)' },
            { value: 'sh', label: 'sh (Shell脚本)' },
            { value: 'cmd', label: 'cmd (Windows命令)' },
            { value: 'powershell', label: 'PowerShell' }
          ]}
        />

        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            命令参数
          </label>
          <textarea
            value={args}
            onChange={(e) => setArgs(e.target.value)}
            className={`
              w-full px-3 py-2 border rounded-lg shadow-sm
              focus:outline-none focus:ring-2 focus:ring-blue-500 focus:border-transparent
              ${errors.args ? 'border-red-500' : 'border-gray-300'}
            `}
            rows={3}
            placeholder="例如: --from iflow-mcp_searxng-simple-mcp searxng-simple-mcp"
          />
          {errors.args && (
            <p className="mt-1 text-sm text-red-600">{errors.args}</p>
          )}
          <p className="mt-1 text-sm text-gray-500">
            用空格分隔多个参数
          </p>
        </div>

        <div>
          <div className="flex items-center justify-between mb-2">
            <label className="block text-sm font-medium text-gray-700">
              环境变量 (可选)
            </label>
            <Button size="sm" variant="ghost" onClick={handleAddEnvVar}>
              + 添加
            </Button>
          </div>
          {envVars.length === 0 ? (
            <p className="text-sm text-gray-500">暂无环境变量</p>
          ) : (
            <div className="space-y-2">
              {envVars.map((envVar, index) => (
                <div key={index} className="flex gap-2">
                  <Input
                    placeholder="变量名"
                    value={envVar.key}
                    onChange={(e) => handleEnvVarChange(index, 'key', e.target.value)}
                    className="flex-1"
                  />
                  <Input
                    placeholder="变量值"
                    type="password"
                    value={envVar.value}
                    onChange={(e) => handleEnvVarChange(index, 'value', e.target.value)}
                    className="flex-1"
                  />
                  <Button
                    size="sm"
                    variant="danger"
                    onClick={() => handleRemoveEnvVar(index)}
                  >
                    删除
                  </Button>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-blue-50 border border-blue-200 rounded-lg p-3">
          <h4 className="text-sm font-medium text-blue-900 mb-2">配置示例</h4>
          <div className="space-y-2 text-xs text-blue-800">
            <div>
              <p className="font-medium">SearXNG搜索 (无需API密钥):</p>
              <p className="font-mono bg-white p-2 rounded mt-1">
                命令: uvx<br />
                参数: --from iflow-mcp_searxng-simple-mcp searxng-simple-mcp
              </p>
            </div>
            <div>
              <p className="font-medium">Brave搜索:</p>
              <p className="font-mono bg-white p-2 rounded mt-1">
                命令: npx<br />
                参数: -y @modelcontextprotocol/server-brave-search<br />
                环境变量: BRAVE_API_KEY=your-api-key
              </p>
            </div>
          </div>
        </div>
      </div>
    </Modal>
  )
}
