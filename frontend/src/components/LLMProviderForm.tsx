import React, { useState } from 'react'
import { Input } from './Input'
import { Select } from './Select'
import { Button } from './Button'
import { Modal } from './Modal'
import type { LLMProvider, LLMProviderConfig } from '../types/config'

interface LLMProviderFormProps {
  isOpen: boolean
  onClose: () => void
  onSubmit: (config: LLMProviderConfig) => Promise<void>
  onValidate: (config: LLMProviderConfig) => Promise<{ valid: boolean; message: string; error?: string }>
  provider?: LLMProvider | null
  mode: 'add' | 'edit'
}

export const LLMProviderForm: React.FC<LLMProviderFormProps> = ({
  isOpen,
  onClose,
  onSubmit,
  onValidate,
  provider,
  mode
}) => {
  const [formData, setFormData] = useState<LLMProviderConfig>({
    provider_name: provider?.provider_name || '',
    api_key: '',
    base_url: provider?.base_url || 'https://api.openai.com/v1',
    model: provider?.model || 'gpt-4',
    api_type: provider?.api_type || 'openai',
    enabled: provider?.enabled ?? true
  })

  const [errors, setErrors] = useState<Record<string, string>>({})
  const [isSubmitting, setIsSubmitting] = useState(false)
  const [isValidating, setIsValidating] = useState(false)
  const [validationResult, setValidationResult] = useState<{ valid: boolean; message: string; error?: string } | null>(null)
  const [showApiKey, setShowApiKey] = useState(false)

  // Update form data when provider changes (for edit mode)
  React.useEffect(() => {
    if (provider && mode === 'edit') {
      setFormData({
        provider_name: provider.provider_name,
        api_key: provider.api_key_masked || '', // Show masked key
        base_url: provider.base_url,
        model: provider.model,
        api_type: provider.api_type,
        enabled: provider.enabled
      })
    } else if (mode === 'add') {
      setFormData({
        provider_name: '',
        api_key: '',
        base_url: 'https://api.openai.com/v1',
        model: 'gpt-4',
        api_type: 'openai',
        enabled: true
      })
    }
  }, [provider, mode, isOpen])

  const handleChange = (field: keyof LLMProviderConfig, value: any) => {
    setFormData(prev => ({ ...prev, [field]: value }))
    setErrors(prev => ({ ...prev, [field]: '' }))
    setValidationResult(null)
  }

  const handleApiTypeChange = (apiType: 'openai' | 'anthropic') => {
    setFormData(prev => ({
      ...prev,
      api_type: apiType,
      base_url: apiType === 'openai' ? 'https://api.openai.com/v1' : 'https://api.anthropic.com',
      model: apiType === 'openai' ? 'gpt-4' : 'claude-3-opus-20240229'
    }))
    setValidationResult(null)
  }

  const validate = (): boolean => {
    const newErrors: Record<string, string> = {}

    if (!formData.provider_name.trim()) {
      newErrors.provider_name = '提供商名称不能为空'
    }
    // In edit mode, API key is optional (can keep existing key)
    // In add mode, API key is required
    if (mode === 'add' && !formData.api_key.trim()) {
      newErrors.api_key = 'API密钥不能为空'
    }
    if (!formData.base_url.trim()) {
      newErrors.base_url = 'Base URL不能为空'
    }
    if (!formData.model.trim()) {
      newErrors.model = '模型名称不能为空'
    }

    setErrors(newErrors)
    return Object.keys(newErrors).length === 0
  }

  const handleValidate = async () => {
    // Check if API key is masked
    const isMasked = formData.api_key.includes('•')
    
    // In edit mode, if API key is masked or empty, we can't validate
    if (mode === 'edit' && (isMasked || !formData.api_key.trim())) {
      setValidationResult({
        valid: false,
        message: '无法验证',
        error: '请清除并输入新的API密钥以验证连接，或直接保存以保持原有密钥'
      })
      return
    }

    if (!validate()) return

    setIsValidating(true)
    setValidationResult(null)

    try {
      const result = await onValidate(formData)
      setValidationResult(result)
    } catch (error: any) {
      setValidationResult({
        valid: false,
        message: '验证失败',
        error: error.message || '未知错误'
      })
    } finally {
      setIsValidating(false)
    }
  }

  const handleSubmit = async () => {
    if (!validate()) return

    setIsSubmitting(true)

    try {
      // Check if API key is masked (contains bullet points)
      // If it contains bullets, it's either unchanged masked key or partially modified
      // In both cases, we should keep the existing key
      const isMasked = formData.api_key.includes('•')
      
      // If masked and in edit mode, send empty to keep existing
      // If not masked or in add mode, send the actual key
      const submitData = {
        ...formData,
        api_key: (mode === 'edit' && isMasked) ? '' : formData.api_key
      }
      
      await onSubmit(submitData)
      onClose()
      // Reset form
      if (mode === 'add') {
        setFormData({
          provider_name: '',
          api_key: '',
          base_url: 'https://api.openai.com/v1',
          model: 'gpt-4',
          api_type: 'openai',
          enabled: true
        })
      }
      setValidationResult(null)
    } catch (error: any) {
      setErrors({ submit: error.message || '保存失败' })
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title={mode === 'add' ? '添加LLM提供商' : '编辑LLM提供商'}
      size="lg"
      footer={
        <>
          <Button variant="ghost" onClick={onClose} disabled={isSubmitting}>
            取消
          </Button>
          <Button
            variant="secondary"
            onClick={handleValidate}
            loading={isValidating}
            disabled={isSubmitting}
          >
            验证连接
          </Button>
          <Button
            variant="primary"
            onClick={handleSubmit}
            loading={isSubmitting}
            disabled={isValidating}
          >
            {mode === 'add' ? '添加' : '保存'}
          </Button>
        </>
      }
    >
      <div className="space-y-4">
        <Input
          label="提供商名称"
          value={formData.provider_name}
          onChange={(e) => handleChange('provider_name', e.target.value)}
          error={errors.provider_name}
          placeholder="例如: openai, anthropic, deepseek"
          disabled={mode === 'edit'}
          helperText={mode === 'edit' ? '提供商名称不可修改' : ''}
        />

        <Select
          label="API类型"
          value={formData.api_type}
          onChange={(e) => handleApiTypeChange(e.target.value as 'openai' | 'anthropic')}
          options={[
            { value: 'openai', label: 'OpenAI格式' },
            { value: 'anthropic', label: 'Anthropic格式' }
          ]}
        />

        <div className="relative">
          <label className="block text-sm font-medium text-gray-700 mb-1">
            API密钥
            {mode === 'edit' && provider?.has_api_key && (
              <span className="ml-2 text-xs text-green-600">✓ 已配置</span>
            )}
          </label>
          <div className="relative">
            <input
              type={showApiKey ? 'text' : 'password'}
              value={formData.api_key}
              onChange={(e) => handleChange('api_key', e.target.value)}
              placeholder={mode === 'add' ? "sk-..." : ""}
              className={`w-full px-3 py-2 pr-10 border rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500 ${
                errors.api_key ? 'border-red-500' : 'border-gray-300'
              }`}
              autoComplete="new-password"
            />
            <button
              type="button"
              onClick={() => setShowApiKey(!showApiKey)}
              className="absolute right-2 top-1/2 -translate-y-1/2 text-gray-500 hover:text-gray-700"
              title={showApiKey ? "隐藏密钥" : "显示密钥"}
            >
              {showApiKey ? (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
                </svg>
              ) : (
                <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
              )}
            </button>
          </div>
          {errors.api_key && (
            <p className="text-sm text-red-600 mt-1">{errors.api_key}</p>
          )}
          {mode === 'edit' && provider?.has_api_key && formData.api_key.includes('•') && (
            <p className="text-xs text-gray-500 mt-1">已保存密钥（已掩码显示）。清除并输入新密钥可更新。</p>
          )}
        </div>

        <Input
          label="Base URL"
          value={formData.base_url}
          onChange={(e) => handleChange('base_url', e.target.value)}
          error={errors.base_url}
          placeholder="https://api.openai.com/v1"
          helperText="API的基础URL地址"
        />

        <Input
          label="模型名称"
          value={formData.model}
          onChange={(e) => handleChange('model', e.target.value)}
          error={errors.model}
          placeholder="gpt-4"
          helperText="要使用的模型名称"
        />

        <div className="flex items-center gap-2">
          <input
            type="checkbox"
            id="enabled"
            checked={formData.enabled}
            onChange={(e) => handleChange('enabled', e.target.checked)}
            className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
          />
          <label htmlFor="enabled" className="text-sm text-gray-700">
            启用此提供商
          </label>
        </div>

        {validationResult && (
          <div
            className={`p-3 rounded-lg ${
              validationResult.valid
                ? 'bg-green-50 border border-green-200'
                : 'bg-red-50 border border-red-200'
            }`}
          >
            <p
              className={`text-sm ${
                validationResult.valid ? 'text-green-800' : 'text-red-800'
              }`}
            >
              {validationResult.message}
            </p>
            {validationResult.error && (
              <p className="text-xs text-red-600 mt-1">{validationResult.error}</p>
            )}
          </div>
        )}

        {errors.submit && (
          <div className="p-3 rounded-lg bg-red-50 border border-red-200">
            <p className="text-sm text-red-800">{errors.submit}</p>
          </div>
        )}
      </div>
    </Modal>
  )
}
