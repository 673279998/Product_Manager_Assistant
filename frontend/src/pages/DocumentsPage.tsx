/**
 * Documents Page - Generate and manage product documents
 */
import React, { useState, useEffect } from 'react'
import { Loading } from '../components/Loading'
import { MarkdownEditor } from '../components/MarkdownEditor'
import { useToast } from '../components/Toast'
import { getAllProjects } from '../services/projectService'
import { getLLMProviders } from '../services/configService'
import {
  getDocumentTemplates,
  generateDocument,
  getProjectDocuments,
  updateDocument,
  deleteDocument,
  exportDocument
} from '../services/documentService'
import type { DocumentTemplate, Document } from '../types/document'
import type { Project } from '../types/project'

type ViewMode = 'list' | 'generate' | 'edit'

export const DocumentsPage: React.FC = () => {
  const toast = useToast()
  const [viewMode, setViewMode] = useState<ViewMode>('list')
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState<string | null>(null)

  // Data
  const [templates, setTemplates] = useState<DocumentTemplate[]>([])
  const [documents, setDocuments] = useState<Document[]>([])
  const [projects, setProjects] = useState<Project[]>([])
  const [llmProviders, setLlmProviders] = useState<Array<{ name: string; model: string }>>([])

  // Generate form state
  const [selectedTemplate, setSelectedTemplate] = useState<DocumentTemplate | null>(null)
  const [documentTitle, setDocumentTitle] = useState('')
  const [templateData, setTemplateData] = useState<Record<string, string>>({})
  const [selectedProvider, setSelectedProvider] = useState('')
  const [selectedProjectId, setSelectedProjectId] = useState<string | undefined>(undefined)

  // Edit state
  const [editingDocument, setEditingDocument] = useState<Document | null>(null)
  const [editTitle, setEditTitle] = useState('')
  const [editContent, setEditContent] = useState('')
  const [isSaving, setIsSaving] = useState(false)

  // Export modal state
  const [exportModalOpen, setExportModalOpen] = useState(false)
  const [exportingDocument, setExportingDocument] = useState<Document | null>(null)
  const [exportFormat, setExportFormat] = useState<'markdown' | 'pdf' | 'docx'>('markdown')
  const [isExporting, setIsExporting] = useState(false)

  // Delete confirmation state
  const [deleteModalOpen, setDeleteModalOpen] = useState(false)
  const [deletingDocument, setDeletingDocument] = useState<Document | null>(null)
  const [isDeleting, setIsDeleting] = useState(false)

  // Field name translations
  const FIELD_TRANSLATIONS: Record<string, string> = {
    product_name: '产品名称',
    category: '类别',
    target_market: '目标市场',
    innovation_features: '创新特性',
    competitive_analysis: '竞争分析',
    market_research: '市场调研',
    product_category: '产品类别',
    competitor_data: '竞品数据',
    consumer_insights: '消费者洞察',
    trend_analysis: '趋势分析',
    features: '功能特性',
    technical_specs: '技术规格',
    quality_standards: '质量标准',
    regulatory_info: '法规信息',
    project_title: '项目标题',
    innovation_type: '创新类型',
    objectives: '目标',
    background: '背景',
    methodology: '方法论',
    expected_outcomes: '预期成果',
    timeline: '时间线',
    target_audience: '目标受众',
    research_methodology: '研究方法',
    findings: '发现',
    recommendations: '建议',
    competitors: '竞争对手',
    market_positioning: '市场定位',
    swot_analysis: 'SWOT分析',
    strategic_recommendations: '战略建议'
  }

  // Load initial data
  useEffect(() => {
    loadTemplates()
    loadLLMProviders()
    loadProjects()
    loadDocuments()
  }, [])

  const loadTemplates = async () => {
    try {
      const data = await getDocumentTemplates()
      setTemplates(data)
    } catch (err: any) {
      if (err.code === 'ERR_CANCELED' || err.isCancelled) return
      console.error('Failed to load templates:', err)
      toast.error('加载模板失败')
    }
  }

  const loadLLMProviders = async () => {
    try {
      const response = await getLLMProviders()
      // Filter only enabled providers with API keys
      const providersList = response.providers
        .filter(p => p.enabled && p.has_api_key)
        .map(p => ({
          name: p.provider_name,
          model: p.model
        }))
      setLlmProviders(providersList)

      if (providersList.length > 0) {
        setSelectedProvider(providersList[0].name)
      } else {
        setError('请先在设置页面配置至少一个 LLM 提供商')
      }
    } catch (err: any) {
      if (err.code === 'ERR_CANCELED' || err.isCancelled) return
      console.error('Failed to load LLM providers:', err)
      setError('加载 LLM 提供商失败')
    }
  }

  const loadProjects = async () => {
    try {
      const response = await getAllProjects()
      setProjects(response.projects)
    } catch (err: any) {
      if (err.code === 'ERR_CANCELED' || err.isCancelled) return
      console.error('Failed to load projects:', err)
    }
  }

  const loadDocuments = async () => {
    try {
      // For now, load all documents (in a real app, might want to filter by project)
      // Since there's no "get all documents" endpoint, we'll load per project
      const allDocs: Document[] = []
      for (const project of projects) {
        const docs = await getProjectDocuments(project.id)
        allDocs.push(...docs)
      }
      setDocuments(allDocs)
    } catch (err) {
      console.error('Failed to load documents:', err)
    }
  }

  const handleSelectTemplate = (template: DocumentTemplate) => {
    setSelectedTemplate(template)
    setDocumentTitle('')
    setTemplateData({})
    setViewMode('generate')
  }

  const handleTemplateDataChange = (field: string, value: string) => {
    setTemplateData(prev => ({
      ...prev,
      [field]: value
    }))
  }

  const handleGenerateDocument = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!selectedTemplate) {
      toast.error('请选择文档模板')
      return
    }

    if (!documentTitle.trim()) {
      toast.error('请输入文档标题')
      return
    }

    // Validate required fields
    const missingFields = selectedTemplate.required_fields.filter(
      field => !templateData[field]?.trim()
    )
    if (missingFields.length > 0) {
      toast.error(`请填写必需字段: ${missingFields.join(', ')}`)
      return
    }

    setIsLoading(true)
    setError(null)

    try {
      const document = await generateDocument({
        project_id: selectedProjectId,
        template_type: selectedTemplate.template_type as any,
        title: documentTitle.trim(),
        data: templateData,
        llm_provider: selectedProvider
      })

      toast.success('文档生成成功')
      setDocuments(prev => [document, ...prev])

      // Switch to edit mode
      setEditingDocument(document)
      setEditTitle(document.title)
      setEditContent(document.content)
      setViewMode('edit')
    } catch (err: any) {
      if (err.code === 'ERR_CANCELED' || err.isCancelled) return
      console.error('Document generation failed:', err)
      setError(err.response?.data?.detail || '文档生成失败，请重试')
      toast.error('生成失败')
    } finally {
      setIsLoading(false)
    }
  }

  const handleEditDocument = (document: Document) => {
    setEditingDocument(document)
    setEditTitle(document.title)
    setEditContent(document.content)
    setViewMode('edit')
  }

  const handleSaveDocument = async () => {
    if (!editingDocument) return

    if (!editTitle.trim()) {
      toast.error('文档标题不能为空')
      return
    }

    setIsSaving(true)

    try {
      const updated = await updateDocument(editingDocument.id, {
        title: editTitle.trim(),
        content: editContent
      })

      toast.success('文档已保存')
      setDocuments(prev =>
        prev.map(doc => (doc.id === updated.id ? updated : doc))
      )
      setEditingDocument(updated)
    } catch (err: any) {
      if (err.code === 'ERR_CANCELED' || err.isCancelled) return
      console.error('Save failed:', err)
      toast.error(err) // Pass error object directly
    } finally {
      setIsSaving(false)
    }
  }

  const handleOpenExportModal = (document: Document) => {
    setExportingDocument(document)
    setExportFormat('markdown')
    setExportModalOpen(true)
  }

  const handleCloseExportModal = () => {
    setExportModalOpen(false)
    setExportingDocument(null)
    setExportFormat('markdown')
  }

  const handleExportDocument = async () => {
    if (!exportingDocument) return

    setIsExporting(true)

    try {
      const result = await exportDocument(exportingDocument.id, {
        format: exportFormat
      })

      toast.success(`文档已导出: ${result.file_name}`)
      handleCloseExportModal()
    } catch (err: any) {
      console.error('Export failed:', err)
      toast.error(err) // Pass error object directly
    } finally {
      setIsExporting(false)
    }
  }

  const handleOpenDeleteModal = (document: Document) => {
    setDeletingDocument(document)
    setDeleteModalOpen(true)
  }

  const handleCloseDeleteModal = () => {
    setDeleteModalOpen(false)
    setDeletingDocument(null)
  }

  const handleDeleteDocument = async () => {
    if (!deletingDocument) return

    setIsDeleting(true)

    try {
      await deleteDocument(deletingDocument.id)
      toast.success('文档已删除')
      setDocuments(prev => prev.filter(doc => doc.id !== deletingDocument.id))
      handleCloseDeleteModal()

      // If we're editing this document, go back to list
      if (editingDocument?.id === deletingDocument.id) {
        setViewMode('list')
        setEditingDocument(null)
      }
    } catch (err: any) {
      console.error('Delete failed:', err)
      toast.error(err) // Pass error object directly
    } finally {
      setIsDeleting(false)
    }
  }

  if (llmProviders.length === 0 && !error) {
    return (
      <div className="flex items-center justify-center h-64">
        <Loading />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900 mb-2">文档生成</h2>
          <p className="text-gray-600">使用 AI 生成专业的产品文档</p>
        </div>

        {/* View Mode Buttons */}
        <div className="flex space-x-2">
          <button
            onClick={() => setViewMode('list')}
            className={`px-4 py-2 text-sm font-medium rounded-md ${
              viewMode === 'list'
                ? 'bg-blue-600 text-white'
                : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
            }`}
          >
            文档列表
          </button>
          <button
            onClick={() => {
              setSelectedTemplate(null)
              setViewMode('generate')
            }}
            className={`px-4 py-2 text-sm font-medium rounded-md ${
              viewMode === 'generate'
                ? 'bg-blue-600 text-white'
                : 'bg-white text-gray-700 border border-gray-300 hover:bg-gray-50'
            }`}
          >
            生成新文档
          </button>
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-lg p-4">
          <div className="flex items-start">
            <div className="flex-shrink-0">
              <svg className="h-5 w-5 text-red-400" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zM8.707 7.293a1 1 0 00-1.414 1.414L8.586 10l-1.293 1.293a1 1 0 101.414 1.414L10 11.414l1.293 1.293a1 1 0 001.414-1.414L11.414 10l1.293-1.293a1 1 0 00-1.414-1.414L10 8.586 8.707 7.293z" clipRule="evenodd" />
              </svg>
            </div>
            <div className="ml-3 flex-1">
              <p className="text-sm text-red-800">{error}</p>
            </div>
            <button
              onClick={() => setError(null)}
              className="ml-3 flex-shrink-0 text-red-400 hover:text-red-600"
            >
              <svg className="h-5 w-5" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" fill="currentColor">
                <path fillRule="evenodd" d="M4.293 4.293a1 1 0 011.414 0L10 8.586l4.293-4.293a1 1 0 111.414 1.414L11.414 10l4.293 4.293a1 1 0 01-1.414 1.414L10 11.414l-4.293 4.293a1 1 0 01-1.414-1.414L8.586 10 4.293 5.707a1 1 0 010-1.414z" clipRule="evenodd" />
              </svg>
            </button>
          </div>
        </div>
      )}

      {/* List View */}
      {viewMode === 'list' && (
        <div className="bg-white rounded-lg shadow">
          {documents.length === 0 ? (
            <div className="p-12 text-center">
              <svg className="mx-auto h-12 w-12 text-gray-400" fill="none" viewBox="0 0 24 24" stroke="currentColor">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
              </svg>
              <p className="text-gray-500 mt-4">
                还没有文档，点击"生成新文档"开始创建
              </p>
            </div>
          ) : (
            <div className="divide-y divide-gray-200">
              {documents.map((document) => (
                <div key={document.id} className="p-6 hover:bg-gray-50">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="text-lg font-semibold text-gray-900 mb-1">
                        {document.title}
                      </h3>
                      <div className="flex items-center space-x-4 text-sm text-gray-500">
                        <span>
                          模板: {templates.find(t => t.template_type === document.template_type)?.name || document.template_type}
                        </span>
                        <span>
                          创建于: {new Date(document.created_at).toLocaleString('zh-CN')}
                        </span>
                      </div>
                    </div>
                    <div className="flex items-center space-x-2 ml-4">
                      <button
                        onClick={() => handleEditDocument(document)}
                        className="px-3 py-1 text-sm font-medium text-blue-600 hover:text-blue-700 border border-blue-600 rounded-md hover:bg-blue-50"
                      >
                        编辑
                      </button>
                      <button
                        onClick={() => handleOpenExportModal(document)}
                        className="px-3 py-1 text-sm font-medium text-green-600 hover:text-green-700 border border-green-600 rounded-md hover:bg-green-50"
                      >
                        导出
                      </button>
                      <button
                        onClick={() => handleOpenDeleteModal(document)}
                        className="px-3 py-1 text-sm font-medium text-red-600 hover:text-red-700 border border-red-600 rounded-md hover:bg-red-50"
                      >
                        删除
                      </button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {/* Generate View */}
      {viewMode === 'generate' && (
        <div>
          {!selectedTemplate ? (
            <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
              {templates.map((template) => (
                <div
                  key={template.template_type}
                  className="bg-white rounded-lg shadow p-6 hover:shadow-lg transition-shadow cursor-pointer"
                  onClick={() => handleSelectTemplate(template)}
                >
                  <h3 className="text-lg font-semibold text-gray-900 mb-2">
                    {template.name}
                  </h3>
                  <p className="text-sm text-gray-600 mb-4">
                    {template.description}
                  </p>
                  <div className="text-xs text-gray-500">
                    必需字段: {template.required_fields.map(f => FIELD_TRANSLATIONS[f] || f).join(', ')}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <div className="bg-white rounded-lg shadow p-6">
              <div className="flex items-center justify-between mb-6">
                <h3 className="text-lg font-semibold text-gray-900">
                  生成 {selectedTemplate.name}
                </h3>
                <button
                  onClick={() => setSelectedTemplate(null)}
                  className="text-sm text-gray-600 hover:text-gray-900"
                >
                  ← 返回选择模板
                </button>
              </div>

              <form onSubmit={handleGenerateDocument} className="space-y-4">
                {/* Document Title */}
                <div>
                  <label htmlFor="docTitle" className="block text-sm font-medium text-gray-700 mb-1">
                    文档标题 *
                  </label>
                  <input
                    type="text"
                    id="docTitle"
                    value={documentTitle}
                    onChange={(e) => setDocumentTitle(e.target.value)}
                    placeholder="输入文档标题"
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    disabled={isLoading}
                  />
                </div>

                {/* Template Fields */}
                {selectedTemplate.required_fields.map((field) => (
                  <div key={field}>
                    <label htmlFor={field} className="block text-sm font-medium text-gray-700 mb-1">
                      {FIELD_TRANSLATIONS[field] || field} *
                    </label>
                    <input
                      type="text"
                      id={field}
                      value={templateData[field] || ''}
                      onChange={(e) => handleTemplateDataChange(field, e.target.value)}
                      placeholder={`输入 ${FIELD_TRANSLATIONS[field] || field}`}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      disabled={isLoading}
                    />
                  </div>
                ))}

                {/* LLM Provider */}
                <div>
                  <label htmlFor="llmProvider" className="block text-sm font-medium text-gray-700 mb-1">
                    LLM 提供商
                  </label>
                  <select
                    id="llmProvider"
                    value={selectedProvider}
                    onChange={(e) => setSelectedProvider(e.target.value)}
                    className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                    disabled={isLoading}
                  >
                    {llmProviders.map((provider) => (
                      <option key={provider.name} value={provider.name}>
                        {provider.name} ({provider.model})
                      </option>
                    ))}
                  </select>
                </div>

                {/* Project Association */}
                {projects.length > 0 && (
                  <div>
                    <label htmlFor="project" className="block text-sm font-medium text-gray-700 mb-1">
                      关联项目（可选）
                    </label>
                    <select
                      id="project"
                      value={selectedProjectId || ''}
                      onChange={(e) => setSelectedProjectId(e.target.value || undefined)}
                      className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
                      disabled={isLoading}
                    >
                      <option value="">不关联项目</option>
                      {projects.map((project) => (
                        <option key={project.id} value={project.id}>
                          {project.name}
                        </option>
                      ))}
                    </select>
                  </div>
                )}

                {/* Submit Button */}
                <div className="flex justify-end space-x-3 pt-4">
                  <button
                    type="button"
                    onClick={() => setSelectedTemplate(null)}
                    disabled={isLoading}
                    className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50"
                  >
                    取消
                  </button>
                  <button
                    type="submit"
                    disabled={isLoading}
                    className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
                  >
                    {isLoading ? '生成中...' : '生成文档'}
                  </button>
                </div>
              </form>

              {isLoading && (
                <div className="mt-6">
                  <Loading />
                  <p className="text-center text-gray-600 mt-4">
                    正在生成文档，这可能需要一些时间...
                  </p>
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {/* Edit View */}
      {viewMode === 'edit' && editingDocument && (
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-6">
            <h3 className="text-lg font-semibold text-gray-900">
              编辑文档
            </h3>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => handleOpenExportModal(editingDocument)}
                className="px-3 py-1 text-sm font-medium text-green-600 hover:text-green-700 border border-green-600 rounded-md hover:bg-green-50"
              >
                导出
              </button>
              <button
                onClick={() => setViewMode('list')}
                className="text-sm text-gray-600 hover:text-gray-900"
              >
                ← 返回列表
              </button>
            </div>
          </div>

          <div className="space-y-4">
            {/* Title */}
            <div>
              <label htmlFor="editTitle" className="block text-sm font-medium text-gray-700 mb-1">
                文档标题
              </label>
              <input
                type="text"
                id="editTitle"
                value={editTitle}
                onChange={(e) => setEditTitle(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            {/* Content Editor */}
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                文档内容
              </label>
              <MarkdownEditor
                value={editContent}
                onChange={setEditContent}
                disabled={isSaving}
              />
            </div>

            {/* Save Button */}
            <div className="flex justify-end">
              <button
                onClick={handleSaveDocument}
                disabled={isSaving}
                className="px-4 py-2 text-sm font-medium text-white bg-blue-600 rounded-md hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
              >
                {isSaving ? '保存中...' : '保存文档'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Export Modal */}
      {exportModalOpen && exportingDocument && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              导出文档
            </h3>

            <div className="mb-4">
              <p className="text-sm text-gray-600 mb-2">{exportingDocument.title}</p>
            </div>

            {/* Format Selection */}
            <div className="mb-6">
              <label className="block text-sm font-medium text-gray-700 mb-2">
                选择导出格式
              </label>
              <div className="space-y-2">
                <label className="flex items-center">
                  <input
                    type="radio"
                    value="markdown"
                    checked={exportFormat === 'markdown'}
                    onChange={(e) => setExportFormat(e.target.value as any)}
                    className="mr-2"
                  />
                  <span className="text-sm text-gray-700">Markdown (.md)</span>
                </label>
                <label className="flex items-center">
                  <input
                    type="radio"
                    value="pdf"
                    checked={exportFormat === 'pdf'}
                    onChange={(e) => setExportFormat(e.target.value as any)}
                    className="mr-2"
                  />
                  <span className="text-sm text-gray-700">PDF (.pdf)</span>
                </label>
                <label className="flex items-center">
                  <input
                    type="radio"
                    value="docx"
                    checked={exportFormat === 'docx'}
                    onChange={(e) => setExportFormat(e.target.value as any)}
                    className="mr-2"
                  />
                  <span className="text-sm text-gray-700">Word (.docx)</span>
                </label>
              </div>
            </div>

            {/* Actions */}
            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={handleCloseExportModal}
                disabled={isExporting}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50"
              >
                取消
              </button>
              <button
                type="button"
                onClick={handleExportDocument}
                disabled={isExporting}
                className="px-4 py-2 text-sm font-medium text-white bg-green-600 rounded-md hover:bg-green-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
              >
                {isExporting ? '导出中...' : '导出'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Delete Confirmation Modal */}
      {deleteModalOpen && deletingDocument && (
        <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-lg shadow-xl max-w-md w-full p-6">
            <h3 className="text-lg font-semibold text-gray-900 mb-4">
              确认删除
            </h3>

            <p className="text-sm text-gray-600 mb-6">
              确定要删除文档 "{deletingDocument.title}" 吗？此操作无法撤销。
            </p>

            {/* Actions */}
            <div className="flex justify-end space-x-3">
              <button
                type="button"
                onClick={handleCloseDeleteModal}
                disabled={isDeleting}
                className="px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-md hover:bg-gray-50 disabled:opacity-50"
              >
                取消
              </button>
              <button
                type="button"
                onClick={handleDeleteDocument}
                disabled={isDeleting}
                className="px-4 py-2 text-sm font-medium text-white bg-red-600 rounded-md hover:bg-red-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
              >
                {isDeleting ? '删除中...' : '确认删除'}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default DocumentsPage
