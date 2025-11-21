import React from 'react'
import { Modal } from './Modal'
import { Button } from './Button'
import type { ImportPreview, ImportValidationError } from '../services/exportImportService'

interface ImportPreviewModalProps {
  isOpen: boolean
  onClose: () => void
  onConfirm: (overwrite: boolean) => void
  preview?: ImportPreview
  errors?: ImportValidationError[]
  loading?: boolean
  projectExists?: boolean
}

export const ImportPreviewModal: React.FC<ImportPreviewModalProps> = ({
  isOpen,
  onClose,
  onConfirm,
  preview,
  errors,
  loading = false,
  projectExists = false
}) => {
  const hasErrors = errors && errors.length > 0

  return (
    <Modal
      isOpen={isOpen}
      onClose={onClose}
      title="导入预览"
      size="lg"
    >
      <div className="space-y-4">
        {/* Validation Errors */}
        {hasErrors && (
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <h4 className="text-sm font-medium text-red-800 mb-2">
              验证失败
            </h4>
            <ul className="space-y-1">
              {errors.map((error, index) => (
                <li key={index} className="text-sm text-red-700">
                  <span className="font-medium">{error.field}:</span> {error.message}
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* Preview */}
        {preview && !hasErrors && (
          <>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <h4 className="text-sm font-medium text-blue-800 mb-3">
                项目信息
              </h4>
              <dl className="space-y-2">
                <div className="flex justify-between text-sm">
                  <dt className="text-gray-600">项目名称:</dt>
                  <dd className="font-medium text-gray-900">{preview.project_name}</dd>
                </div>
                {preview.category && (
                  <div className="flex justify-between text-sm">
                    <dt className="text-gray-600">类别:</dt>
                    <dd className="font-medium text-gray-900">{preview.category}</dd>
                  </div>
                )}
                <div className="flex justify-between text-sm">
                  <dt className="text-gray-600">项目ID:</dt>
                  <dd className="font-mono text-xs text-gray-700">{preview.project_id}</dd>
                </div>
                <div className="flex justify-between text-sm">
                  <dt className="text-gray-600">创建时间:</dt>
                  <dd className="text-gray-700">
                    {new Date(preview.created_at).toLocaleString('zh-CN')}
                  </dd>
                </div>
              </dl>
            </div>

            <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
              <h4 className="text-sm font-medium text-gray-800 mb-3">
                包含内容
              </h4>
              <div className="grid grid-cols-3 gap-4">
                <div className="text-center">
                  <div className="text-2xl font-bold text-blue-600">
                    {preview.analyses_count}
                  </div>
                  <div className="text-xs text-gray-600 mt-1">分析报告</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-green-600">
                    {preview.innovations_count}
                  </div>
                  <div className="text-xs text-gray-600 mt-1">创新建议</div>
                </div>
                <div className="text-center">
                  <div className="text-2xl font-bold text-purple-600">
                    {preview.documents_count}
                  </div>
                  <div className="text-xs text-gray-600 mt-1">文档</div>
                </div>
              </div>
            </div>

            {/* Project Exists Warning */}
            {projectExists && (
              <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                <div className="flex items-start">
                  <svg
                    className="w-5 h-5 text-yellow-600 mt-0.5 mr-3 flex-shrink-0"
                    fill="currentColor"
                    viewBox="0 0 20 20"
                  >
                    <path
                      fillRule="evenodd"
                      d="M8.257 3.099c.765-1.36 2.722-1.36 3.486 0l5.58 9.92c.75 1.334-.213 2.98-1.742 2.98H4.42c-1.53 0-2.493-1.646-1.743-2.98l5.58-9.92zM11 13a1 1 0 11-2 0 1 1 0 012 0zm-1-8a1 1 0 00-1 1v3a1 1 0 002 0V6a1 1 0 00-1-1z"
                      clipRule="evenodd"
                    />
                  </svg>
                  <div>
                    <h4 className="text-sm font-medium text-yellow-800">
                      项目已存在
                    </h4>
                    <p className="text-sm text-yellow-700 mt-1">
                      系统中已存在相同ID的项目。您可以选择覆盖现有项目或取消导入。
                    </p>
                  </div>
                </div>
              </div>
            )}
          </>
        )}

        {/* Actions */}
        <div className="flex justify-end space-x-3 pt-4 border-t">
          <Button
            variant="secondary"
            onClick={onClose}
            disabled={loading}
          >
            取消
          </Button>
          {preview && !hasErrors && (
            <>
              {projectExists ? (
                <>
                  <Button
                    onClick={() => onConfirm(false)}
                    disabled={loading}
                  >
                    {loading ? '导入中...' : '跳过'}
                  </Button>
                  <Button
                    variant="danger"
                    onClick={() => onConfirm(true)}
                    disabled={loading}
                  >
                    {loading ? '导入中...' : '覆盖并导入'}
                  </Button>
                </>
              ) : (
                <Button
                  onClick={() => onConfirm(false)}
                  disabled={loading}
                >
                  {loading ? '导入中...' : '确认导入'}
                </Button>
              )}
            </>
          )}
        </div>
      </div>
    </Modal>
  )
}
