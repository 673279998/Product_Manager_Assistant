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
    if (!formData.api_key.trim()) {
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
      await onSubmit(formData)
      onClose()
      // Reset form - but don't clear the API key field in edit mode
      if (mode === 'add') {
        setFormData({
          provider_name: '',
          api_key: '',
          base_url: 'https://api.openai.com/v1',
          model: 'gpt-4',
          api_type: 'openai',
          enabled: true
        })
      } else {
        setFormData({
          provider_name: provider?.provider_name || '',
          api_key: '',
          base_url: provider?.base_url || 'https://api.openai.com/v1',
          model: provider?.model || 'gpt-4',
          api_type: provider?.api_type || 'openai',
          enabled: provider?.enabled ?? true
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

        <Input
          label="API密钥"
          type="password"
          value={formData.api_key}
          onChange={(e) => handleChange('api_key', e.target.value)}
          error={errors.api_key}
          placeholder="sk-..."
          helperText={mode === 'edit' && provider?.has_api_key ? '留空则保持原密钥不变' : ''}
        />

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
