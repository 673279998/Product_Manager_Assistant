/**
 * Error Handling Demo Page
 * Demonstrates all error handling and user feedback features
 */

import React, { useState } from 'react'
import { Button } from '../components/Button'
import { useToast } from '../components/Toast'
import { ErrorDisplay } from '../components/ErrorDisplay'
import { Loading } from '../components/Loading'
import { useErrorHandler, useLoadingState, useMultipleLoadingStates } from '../hooks'

export const ErrorHandlingDemoPage: React.FC = () => {
  const toast = useToast()
  const { handleError } = useErrorHandler({ context: 'ErrorHandlingDemo' })
  const { isLoading, withLoading } = useLoadingState({ minDuration: 500 })
  const multiLoading = useMultipleLoadingStates()
  const [showError, setShowError] = useState(false)
  const [throwError, setThrowError] = useState(false)

  // Simulate async operation
  const simulateAsyncOperation = async (duration: number) => {
    return new Promise((resolve) => setTimeout(resolve, duration))
  }

  // Simulate error
  const simulateError = async () => {
    throw new Error('这是一个模拟的错误')
  }

  // Toast demonstrations
  const handleSuccessToast = () => {
    toast.success('操作成功！')
  }

  const handleErrorToast = () => {
    toast.error('操作失败，请重试')
  }

  const handleWarningToast = () => {
    toast.warning('请注意这个警告')
  }

  const handleInfoToast = () => {
    toast.info('这是一条提示信息')
  }

  // Loading state demonstrations
  const handleLoadingDemo = async () => {
    await withLoading(async () => {
      await simulateAsyncOperation(2000)
      toast.success('操作完成！')
    })
  }

  const handleMultipleLoadingDemo = async (key: string) => {
    multiLoading.setLoading(key, true)
    try {
      await simulateAsyncOperation(2000)
      toast.success(`${key} 操作完成！`)
    } finally {
      multiLoading.setLoading(key, false)
    }
  }

  // Error handling demonstrations
  const handleErrorDemo = async () => {
    try {
      await simulateError()
    } catch (error) {
      handleError(error)
    }
  }

  const handleSilentErrorDemo = async () => {
    try {
      await simulateError()
    } catch (error) {
      handleError(error, { showToast: false })
      console.log('Error handled silently')
    }
  }

  // Error boundary test
  if (throwError) {
    throw new Error('测试 Error Boundary')
  }

  return (
    <div className="max-w-6xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-8">错误处理和用户反馈演示</h1>

      {/* Toast Notifications Section */}
      <section className="mb-12">
        <h2 className="text-2xl font-semibold mb-4">Toast 通知</h2>
        <p className="text-gray-600 mb-4">
          Toast 通知用于显示临时消息，自动消失。
        </p>
        <div className="flex flex-wrap gap-3">
          <Button onClick={handleSuccessToast} variant="primary">
            成功通知
          </Button>
          <Button onClick={handleErrorToast} variant="danger">
            错误通知
          </Button>
          <Button onClick={handleWarningToast} variant="secondary">
            警告通知
          </Button>
          <Button onClick={handleInfoToast} variant="secondary">
            信息通知
          </Button>
        </div>
      </section>

      {/* Loading States Section */}
      <section className="mb-12">
        <h2 className="text-2xl font-semibold mb-4">加载状态</h2>
        <p className="text-gray-600 mb-4">
          加载状态提供视觉反馈，告知用户操作正在进行中。
        </p>
        
        <div className="space-y-4">
          {/* Single Loading State */}
          <div>
            <h3 className="text-lg font-medium mb-2">单一加载状态</h3>
            <Button
              onClick={handleLoadingDemo}
              disabled={isLoading}
              variant="primary"
            >
              {isLoading ? '加载中...' : '开始加载 (2秒)'}
            </Button>
            {isLoading && (
              <div className="mt-4">
                <Loading text="正在处理，请稍候..." />
              </div>
            )}
          </div>

          {/* Multiple Loading States */}
          <div>
            <h3 className="text-lg font-medium mb-2">多个加载状态</h3>
            <div className="flex flex-wrap gap-3">
              <Button
                onClick={() => handleMultipleLoadingDemo('save')}
                disabled={multiLoading.isLoading('save')}
                variant="primary"
              >
                {multiLoading.isLoading('save') ? '保存中...' : '保存'}
              </Button>
              <Button
                onClick={() => handleMultipleLoadingDemo('delete')}
                disabled={multiLoading.isLoading('delete')}
                variant="danger"
              >
                {multiLoading.isLoading('delete') ? '删除中...' : '删除'}
              </Button>
              <Button
                onClick={() => handleMultipleLoadingDemo('export')}
                disabled={multiLoading.isLoading('export')}
                variant="secondary"
              >
                {multiLoading.isLoading('export') ? '导出中...' : '导出'}
              </Button>
            </div>
            {multiLoading.isAnyLoading() && (
              <p className="mt-2 text-sm text-gray-600">
                有操作正在进行中...
              </p>
            )}
          </div>
        </div>
      </section>

      {/* Error Handling Section */}
      <section className="mb-12">
        <h2 className="text-2xl font-semibold mb-4">错误处理</h2>
        <p className="text-gray-600 mb-4">
          错误处理确保用户收到友好的错误提示。
        </p>
        
        <div className="space-y-4">
          {/* Error with Toast */}
          <div>
            <h3 className="text-lg font-medium mb-2">带 Toast 的错误处理</h3>
            <Button onClick={handleErrorDemo} variant="danger">
              触发错误 (显示 Toast)
            </Button>
          </div>

          {/* Silent Error */}
          <div>
            <h3 className="text-lg font-medium mb-2">静默错误处理</h3>
            <Button onClick={handleSilentErrorDemo} variant="secondary">
              触发错误 (不显示 Toast)
            </Button>
            <p className="text-sm text-gray-500 mt-1">
              查看控制台日志
            </p>
          </div>

          {/* Error Display Component */}
          <div>
            <h3 className="text-lg font-medium mb-2">错误显示组件</h3>
            <Button
              onClick={() => setShowError(!showError)}
              variant="secondary"
            >
              {showError ? '隐藏错误' : '显示错误'}
            </Button>
            {showError && (
              <div className="mt-4">
                <ErrorDisplay
                  title="加载失败"
                  message="无法连接到服务器，请检查网络连接"
                  onRetry={() => {
                    toast.info('重试中...')
                    setShowError(false)
                  }}
                />
              </div>
            )}
          </div>

          {/* Error Boundary Test */}
          <div>
            <h3 className="text-lg font-medium mb-2">Error Boundary 测试</h3>
            <Button
              onClick={() => setThrowError(true)}
              variant="danger"
            >
              触发组件错误
            </Button>
            <p className="text-sm text-gray-500 mt-1">
              这将触发 Error Boundary 并显示错误页面
            </p>
          </div>
        </div>
      </section>

      {/* Best Practices Section */}
      <section className="mb-12">
        <h2 className="text-2xl font-semibold mb-4">最佳实践</h2>
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6">
          <ul className="space-y-2 text-gray-700">
            <li className="flex items-start">
              <span className="text-blue-600 mr-2">✓</span>
              <span>始终为异步操作提供加载状态</span>
            </li>
            <li className="flex items-start">
              <span className="text-blue-600 mr-2">✓</span>
              <span>使用 Toast 通知告知用户操作结果</span>
            </li>
            <li className="flex items-start">
              <span className="text-blue-600 mr-2">✓</span>
              <span>为可能失败的操作提供重试选项</span>
            </li>
            <li className="flex items-start">
              <span className="text-blue-600 mr-2">✓</span>
              <span>使用 Error Boundary 捕获组件错误</span>
            </li>
            <li className="flex items-start">
              <span className="text-blue-600 mr-2">✓</span>
              <span>提供清晰、友好的错误消息</span>
            </li>
            <li className="flex items-start">
              <span className="text-blue-600 mr-2">✓</span>
              <span>在开发环境中记录详细的错误信息</span>
            </li>
          </ul>
        </div>
      </section>

      {/* Documentation Link */}
      <section>
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-6">
          <h3 className="text-lg font-semibold mb-2">完整文档</h3>
          <p className="text-gray-600 mb-4">
            查看完整的错误处理文档了解更多详情和示例。
          </p>
          <code className="text-sm bg-white px-3 py-1 rounded border">
            frontend/src/docs/ERROR_HANDLING.md
          </code>
        </div>
      </section>
    </div>
  )
}

export default ErrorHandlingDemoPage
