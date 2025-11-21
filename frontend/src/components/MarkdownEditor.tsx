/**
 * Markdown Editor Component
 * Simple markdown editor with preview
 */
import React, { useState } from 'react'

interface MarkdownEditorProps {
  value: string
  onChange: (value: string) => void
  disabled?: boolean
  placeholder?: string
}

export const MarkdownEditor: React.FC<MarkdownEditorProps> = ({
  value,
  onChange,
  disabled = false,
  placeholder = '在此输入或编辑文档内容...'
}) => {
  const [activeTab, setActiveTab] = useState<'edit' | 'preview'>('edit')

  // Simple markdown to HTML conversion (basic implementation)
  const renderMarkdown = (markdown: string): string => {
    let html = markdown

    // Headers
    html = html.replace(/^### (.*$)/gim, '<h3 class="text-lg font-semibold text-gray-900 mt-4 mb-2">$1</h3>')
    html = html.replace(/^## (.*$)/gim, '<h2 class="text-xl font-semibold text-gray-900 mt-6 mb-3">$1</h2>')
    html = html.replace(/^# (.*$)/gim, '<h1 class="text-2xl font-bold text-gray-900 mt-8 mb-4">$1</h1>')

    // Bold
    html = html.replace(/\*\*(.*?)\*\*/g, '<strong class="font-semibold">$1</strong>')

    // Italic
    html = html.replace(/\*(.*?)\*/g, '<em class="italic">$1</em>')

    // Lists
    html = html.replace(/^\* (.*$)/gim, '<li class="ml-4">$1</li>')
    html = html.replace(/^- (.*$)/gim, '<li class="ml-4">$1</li>')
    html = html.replace(/^(\d+)\. (.*$)/gim, '<li class="ml-4">$2</li>')

    // Wrap consecutive list items in ul
    html = html.replace(/(<li.*<\/li>\n?)+/g, '<ul class="list-disc list-inside space-y-1 mb-4">$&</ul>')

    // Paragraphs
    html = html.replace(/\n\n/g, '</p><p class="mb-4">')
    html = '<p class="mb-4">' + html + '</p>'

    // Line breaks
    html = html.replace(/\n/g, '<br />')

    return html
  }

  return (
    <div className="border border-gray-300 rounded-lg overflow-hidden">
      {/* Tabs */}
      <div className="flex border-b border-gray-300 bg-gray-50">
        <button
          type="button"
          onClick={() => setActiveTab('edit')}
          className={`px-4 py-2 text-sm font-medium ${
            activeTab === 'edit'
              ? 'bg-white text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          编辑
        </button>
        <button
          type="button"
          onClick={() => setActiveTab('preview')}
          className={`px-4 py-2 text-sm font-medium ${
            activeTab === 'preview'
              ? 'bg-white text-blue-600 border-b-2 border-blue-600'
              : 'text-gray-600 hover:text-gray-900'
          }`}
        >
          预览
        </button>
      </div>

      {/* Content */}
      <div className="bg-white">
        {activeTab === 'edit' ? (
          <textarea
            value={value}
            onChange={(e) => onChange(e.target.value)}
            disabled={disabled}
            placeholder={placeholder}
            className="w-full h-96 p-4 font-mono text-sm text-gray-900 focus:outline-none resize-none"
            style={{ minHeight: '400px' }}
          />
        ) : (
          <div
            className="p-4 prose prose-sm max-w-none overflow-auto"
            style={{ minHeight: '400px' }}
            dangerouslySetInnerHTML={{ __html: renderMarkdown(value) }}
          />
        )}
      </div>

      {/* Footer with tips */}
      {activeTab === 'edit' && (
        <div className="bg-gray-50 px-4 py-2 text-xs text-gray-500 border-t border-gray-300">
          支持 Markdown 格式：# 标题，**粗体**，*斜体*，- 列表
        </div>
      )}
    </div>
  )
}
