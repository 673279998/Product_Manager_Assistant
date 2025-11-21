/**
 * Global Error Handler Utilities
 * Provides centralized error handling and user-friendly error messages
 */

import { AxiosError } from 'axios'

export interface AppError {
  message: string
  code?: string
  status?: number
  details?: any
  isNetworkError?: boolean
  isTimeout?: boolean
  isServerError?: boolean
  isClientError?: boolean
}

/**
 * Convert various error types to a standardized AppError
 */
export const normalizeError = (error: unknown): AppError => {
  // Already an AppError
  if (isAppError(error)) {
    return error
  }

  // Axios error
  if (isAxiosError(error)) {
    return handleAxiosError(error)
  }

  // Standard Error object
  if (error instanceof Error) {
    return {
      message: error.message || '发生未知错误',
      code: 'UNKNOWN_ERROR'
    }
  }

  // String error
  if (typeof error === 'string') {
    return {
      message: error,
      code: 'STRING_ERROR'
    }
  }

  // Unknown error type
  return {
    message: '发生未知错误',
    code: 'UNKNOWN_ERROR',
    details: error
  }
}

/**
 * Handle Axios errors specifically
 */
const handleAxiosError = (error: AxiosError): AppError => {
  // Network error (no response)
  if (!error.response) {
    return {
      message: error.code === 'ECONNABORTED' 
        ? '请求超时，请检查网络连接或稍后重试'
        : '网络连接失败，请检查网络设置',
      code: error.code || 'NETWORK_ERROR',
      isNetworkError: true,
      isTimeout: error.code === 'ECONNABORTED'
    }
  }

  // Server responded with error
  const status = error.response.status
  const data = error.response.data as any

  const appError: AppError = {
    message: extractErrorMessage(data, status),
    status,
    details: data,
    isServerError: status >= 500,
    isClientError: status >= 400 && status < 500
  }

  return appError
}

/**
 * Extract user-friendly error message from response data
 */
const extractErrorMessage = (data: any, status: number): string => {
  // Check for message field
  if (data?.message) {
    return data.message
  }

  // Check for detail field (FastAPI)
  if (data?.detail) {
    // Array of validation errors
    if (Array.isArray(data.detail)) {
      return data.detail
        .map((err: any) => {
          const field = err.loc?.join('.') || ''
          const msg = err.msg || ''
          return field ? `${field}: ${msg}` : msg
        })
        .join('; ')
    }
    // String detail
    return data.detail
  }

  // Check for error field
  if (data?.error) {
    return typeof data.error === 'string' ? data.error : JSON.stringify(data.error)
  }

  // Default messages based on status code
  return getDefaultErrorMessage(status)
}

/**
 * Get default error message based on HTTP status code
 */
const getDefaultErrorMessage = (status: number): string => {
  const messages: Record<number, string> = {
    400: '请求参数错误，请检查输入',
    401: '未授权，请检查API密钥配置',
    403: '禁止访问，权限不足',
    404: '请求的资源不存在',
    409: '资源冲突，请刷新后重试',
    422: '数据验证失败，请检查输入',
    429: '请求过于频繁，请稍后重试',
    500: '服务器内部错误，请稍后重试',
    502: '网关错误，服务暂时不可用',
    503: '服务暂时不可用，请稍后重试',
    504: '网关超时，请稍后重试'
  }

  return messages[status] || `请求失败 (${status})`
}

/**
 * Type guard for AppError
 */
const isAppError = (error: unknown): error is AppError => {
  return (
    typeof error === 'object' &&
    error !== null &&
    'message' in error &&
    typeof (error as any).message === 'string'
  )
}

/**
 * Type guard for AxiosError
 */
const isAxiosError = (error: unknown): error is AxiosError => {
  return (
    typeof error === 'object' &&
    error !== null &&
    'isAxiosError' in error &&
    (error as any).isAxiosError === true
  )
}

/**
 * Get user-friendly error message for display
 */
export const getErrorMessage = (error: unknown): string => {
  const normalized = normalizeError(error)
  return normalized.message
}

/**
 * Check if error is a network error
 */
export const isNetworkError = (error: unknown): boolean => {
  const normalized = normalizeError(error)
  return normalized.isNetworkError || false
}

/**
 * Check if error is a timeout error
 */
export const isTimeoutError = (error: unknown): boolean => {
  const normalized = normalizeError(error)
  return normalized.isTimeout || false
}

/**
 * Check if error is a server error (5xx)
 */
export const isServerError = (error: unknown): boolean => {
  const normalized = normalizeError(error)
  return normalized.isServerError || false
}

/**
 * Check if error is a client error (4xx)
 */
export const isClientError = (error: unknown): boolean => {
  const normalized = normalizeError(error)
  return normalized.isClientError || false
}

/**
 * Check if error is retryable
 */
export const isRetryableError = (error: unknown): boolean => {
  const normalized = normalizeError(error)
  return (
    normalized.isNetworkError ||
    normalized.isTimeout ||
    normalized.isServerError ||
    normalized.status === 429 // Rate limit
  )
}

/**
 * Log error to console (development) or error service (production)
 */
export const logError = (error: unknown, context?: string): void => {
  const normalized = normalizeError(error)
  
  if (import.meta.env.DEV) {
    console.error(`[Error${context ? ` - ${context}` : ''}]`, {
      message: normalized.message,
      code: normalized.code,
      status: normalized.status,
      details: normalized.details
    })
  } else {
    // In production, send to error tracking service
    // Example: Sentry.captureException(error)
  }
}

/**
 * Create a user-friendly error message with retry suggestion
 */
export const getErrorMessageWithRetry = (error: unknown): string => {
  const normalized = normalizeError(error)
  const baseMessage = normalized.message

  if (isRetryableError(error)) {
    return `${baseMessage}。请稍后重试。`
  }

  return baseMessage
}
