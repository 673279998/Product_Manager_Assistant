/**
 * ProjectCard component - displays a project card with actions
 */
import React from 'react'
import type { Project } from '../types/project'
import { Button } from './Button'

interface ProjectCardProps {
  project: Project
  onView: (project: Project) => void
  onEdit: (project: Project) => void
  onDelete: (project: Project) => void
}

const statusColors: Record<string, string> = {
  planning: 'bg-blue-100 text-blue-800',
  active: 'bg-green-100 text-green-800',
  completed: 'bg-gray-100 text-gray-800',
  on_hold: 'bg-yellow-100 text-yellow-800',
}

const statusLabels: Record<string, string> = {
  planning: '规划中',
  active: '进行中',
  completed: '已完成',
  on_hold: '暂停',
}

export const ProjectCard: React.FC<ProjectCardProps> = ({
  project,
  onView,
  onEdit,
  onDelete,
}) => {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
    })
  }

  const statusColor = statusColors[project.status] || 'bg-gray-100 text-gray-800'
  const statusLabel = statusLabels[project.status] || project.status

  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
      <div className="flex justify-between items-start mb-4">
        <div className="flex-1">
          <h3 className="text-xl font-semibold text-gray-900 mb-2">
            {project.name}
          </h3>
          <div className="flex items-center gap-2 mb-2">
            <span className={`px-2 py-1 rounded-full text-xs font-medium ${statusColor}`}>
              {statusLabel}
            </span>
            {project.category && (
              <span className="px-2 py-1 rounded-full text-xs font-medium bg-purple-100 text-purple-800">
                {project.category}
              </span>
            )}
          </div>
        </div>
      </div>

      {project.target_market && (
        <div className="mb-3">
          <span className="text-sm text-gray-600">目标市场：</span>
          <span className="text-sm text-gray-900">{project.target_market}</span>
        </div>
      )}

      {project.description && (
        <p className="text-sm text-gray-600 mb-4 line-clamp-2">
          {project.description}
        </p>
      )}

      <div className="flex items-center justify-between pt-4 border-t border-gray-200">
        <div className="text-xs text-gray-500">
          更新于 {formatDate(project.updated_at)}
        </div>
        <div className="flex gap-2">
          <Button
            variant="secondary"
            size="sm"
            onClick={() => onView(project)}
          >
            查看
          </Button>
          <Button
            variant="secondary"
            size="sm"
            onClick={() => onEdit(project)}
          >
            编辑
          </Button>
          <Button
            variant="danger"
            size="sm"
            onClick={() => onDelete(project)}
          >
            删除
          </Button>
        </div>
      </div>
    </div>
  )
}
