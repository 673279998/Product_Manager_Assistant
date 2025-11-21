import React from 'react'
import { Button } from './Button'
import type { LLMProvider } from '../types/config'

interface LLMProviderListProps {
  providers: LLMProvider[]
  defaultProvider: string | null
  onEdit: (provider: LLMProvider) => void
  onDelete: (providerName: string) => void
  onSetDefault: (providerName: string) => void
  onToggleEnabled: (providerName: string, enabled: boolean) => void
}

export const LLMProviderList: React.FC<LLMProviderListProps> = ({
  providers,
  defaultProvider,
  onEdit,
  onDelete,
  onSetDefault,
  onToggleEnabled
}) => {
  if (providers.length === 0) {
    return (
      <div className="text-center py-8 text-gray-500">
        <p>暂无配置的LLM提供商</p>
        <p className="text-sm mt-2">点击上方"添加提供商"按钮开始配置</p>
      </div>
    )
  }

  return (
    <div className="space-y-3">
      {providers.map((provider) => (
        <div
          key={provider.provider_name}
          className="border border-gray-200 rounded-lg p-4 hover:border-gray-300 transition-colors"
        >
          <div className="flex items-start justify-between">
            <div className="flex-1">
              <div className="flex items-center gap-2 mb-2">
                <h3 className="text-lg font-semibold text-gray-900">
                  {provider.provider_name}
                </h3>
                {defaultProvider === provider.provider_name && (
                  <span className="px-2 py-0.5 text-xs font-medium bg-blue-100 text-blue-800 rounded">
                    默认
                  </span>
                )}
                <span
                  className={`px-2 py-0.5 text-xs font-medium rounded ${
                    provider.enabled
                      ? 'bg-green-100 text-green-800'
                      : 'bg-gray-100 text-gray-800'
                  }`}
                >
                  {provider.enabled ? '已启用' : '已禁用'}
                </span>
              </div>

              <div className="space-y-1 text-sm text-gray-600">
                <div className="flex items-center gap-2">
                  <span className="font-medium">类型:</span>
                  <span className="px-2 py-0.5 bg-gray-100 rounded text-xs">
                    {provider.api_type === 'openai' ? 'OpenAI格式' : 'Anthropic格式'}
                  </span>
                </div>
                <div>
                  <span className="font-medium">Base URL:</span> {provider.base_url}
                </div>
                <div>
                  <span className="font-medium">模型:</span> {provider.model}
                </div>
                <div className="flex items-center gap-2">
                  <span className="font-medium">API密钥:</span>
                  {provider.has_api_key ? (
                    <span className="text-green-600 flex items-center gap-1">
                      <svg
                        className="h-4 w-4"
                        xmlns="http://www.w3.org/2000/svg"
                        viewBox="0 0 20 20"
                        fill="currentColor"
                      >
                        <path
                          fillRule="evenodd"
                          d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z"
                          clipRule="evenodd"
                        />
                      </svg>
                      已配置
                    </span>
                  ) : (
                    <span className="text-red-600">未配置</span>
                  )}
                </div>
              </div>
            </div>

            <div className="flex flex-col gap-2 ml-4">
              <Button
                size="sm"
                variant="secondary"
                onClick={() => onEdit(provider)}
              >
                编辑
              </Button>
              {defaultProvider !== provider.provider_name && (
                <Button
                  size="sm"
                  variant="ghost"
                  onClick={() => onSetDefault(provider.provider_name)}
                >
                  设为默认
                </Button>
              )}
              <Button
                size="sm"
                variant="ghost"
                onClick={() => onToggleEnabled(provider.provider_name, !provider.enabled)}
              >
                {provider.enabled ? '禁用' : '启用'}
              </Button>
              <Button
                size="sm"
                variant="danger"
                onClick={() => onDelete(provider.provider_name)}
              >
                删除
              </Button>
            </div>
          </div>
        </div>
      ))}
    </div>
  )
}
