/**
 * ProjectsPage - Project management page
 */
import React, { useState, useEffect } from 'react'
import { ProjectCard } from '../components/ProjectCard'
import { Button } from '../components/Button'
import { Input } from '../components/Input'
import { Select } from '../components/Select'
import { Modal } from '../components/Modal'
import { Loading } from '../components/Loading'
import { useToast } from '../components/Toast'
import { shouldLogError } from '../utils/errorHandler'
import type { Project, ProjectCreate, ProjectUpdate } from '../types/project'
import {
  getAllProjects,
  createProject,
  updateProject,
  deleteProject,
} from '../services/projectService'

type ModalMode = 'create' | 'edit' | 'view' | 'delete' | null

export const ProjectsPage: React.FC = () => {
  const [projects, setProjects] = useState<Project[]>([])
  const [loading, setLoading] = useState(true)
  const [modalMode, setModalMode] = useState<ModalMode>(null)
  const [selectedProject, setSelectedProject] = useState<Project | null>(null)
  const toast = useToast()

  // Form state
  const [formData, setFormData] = useState<ProjectCreate>({
    name: '',
    category: '',
    target_market: '',
    description: '',
    status: 'planning',
  })

  // Load projects on mount
  useEffect(() => {
    loadProjects()
  }, [])

  const loadProjects = async () => {
    try {
      setLoading(true)
      const response = await getAllProjects()
      setProjects(response.projects)
    } catch (error: any) {
      if (shouldLogError(error)) {
        console.error('Failed to load projects:', error)
      }
      toast.error(error)
    } finally {
      setLoading(false)
    }
  }

  const handleCreateClick = () => {
    setFormData({
      name: '',
      category: '',
      target_market: '',
      description: '',
      status: 'planning',
    })
    setModalMode('create')
  }

  const handleEditClick = (project: Project) => {
    setSelectedProject(project)
    setFormData({
      name: project.name,
      category: project.category || '',
      target_market: project.target_market || '',
      description: project.description || '',
      status: project.status,
    })
    setModalMode('edit')
  }

  const handleViewClick = (project: Project) => {
    setSelectedProject(project)
    setModalMode('view')
  }

  const handleDeleteClick = (project: Project) => {
    setSelectedProject(project)
    setModalMode('delete')
  }

  const handleCloseModal = () => {
    setModalMode(null)
    setSelectedProject(null)
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!formData.name.trim()) {
      toast.error('项目名称不能为空')
      return
    }

    try {
      if (modalMode === 'create') {
        await createProject(formData)
        toast.success('项目创建成功')
      } else if (modalMode === 'edit' && selectedProject) {
        const updateData: ProjectUpdate = {}
        if (formData.name !== selectedProject.name) updateData.name = formData.name
        if (formData.category !== selectedProject.category) updateData.category = formData.category
        if (formData.target_market !== selectedProject.target_market) {
          updateData.target_market = formData.target_market
        }
        if (formData.description !== selectedProject.description) {
          updateData.description = formData.description
        }
        if (formData.status !== selectedProject.status) updateData.status = formData.status

        await updateProject(selectedProject.id, updateData)
        toast.success('项目更新成功')
      }

      handleCloseModal()
      loadProjects()
    } catch (error) {
      toast.error(error) // Pass error object directly
      console.error('Failed to save project:', error)
    }
  }

  const handleConfirmDelete = async () => {
    if (!selectedProject) return

    try {
      await deleteProject(selectedProject.id)
      toast.success('项目删除成功')
      handleCloseModal()
      loadProjects()
    } catch (error) {
      toast.error(error) // Pass error object directly
      console.error('Failed to delete project:', error)
    }
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
    })
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <Loading size="lg" />
      </div>
    )
  }

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="flex justify-between items-center mb-8">
        <div>
          <h1 className="text-3xl font-bold text-gray-900">产品项目管理</h1>
          <p className="text-gray-600 mt-2">管理您的产品开发项目</p>
        </div>
        <Button onClick={handleCreateClick}>
          创建新项目
        </Button>
      </div>

      {projects.length === 0 ? (
        <div className="text-center py-12">
          <div className="text-gray-400 text-6xl mb-4">📁</div>
          <h3 className="text-xl font-semibold text-gray-700 mb-2">暂无项目</h3>
          <p className="text-gray-500 mb-6">创建您的第一个产品项目开始使用</p>
          <Button onClick={handleCreateClick}>
            创建新项目
          </Button>
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {projects.map((project) => (
            <ProjectCard
              key={project.id}
              project={project}
              onView={handleViewClick}
              onEdit={handleEditClick}
              onDelete={handleDeleteClick}
            />
          ))}
        </div>
      )}

      {/* Create/Edit Modal */}
      {(modalMode === 'create' || modalMode === 'edit') && (
        <Modal
          isOpen={true}
          onClose={handleCloseModal}
          title={modalMode === 'create' ? '创建新项目' : '编辑项目'}
        >
          <form onSubmit={handleSubmit} className="space-y-4">
            <Input
              label="项目名称"
              value={formData.name}
              onChange={(e) => setFormData({ ...formData, name: e.target.value })}
              placeholder="输入项目名称"
              required
            />

            <Input
              label="产品类别"
              value={formData.category}
              onChange={(e) => setFormData({ ...formData, category: e.target.value })}
              placeholder="例如：零食、饮料、调味品"
            />

            <Input
              label="目标市场"
              value={formData.target_market}
              onChange={(e) => setFormData({ ...formData, target_market: e.target.value })}
              placeholder="例如：年轻白领、健身人群"
            />

            <Select
              label="项目状态"
              value={formData.status}
              onChange={(e) => setFormData({ ...formData, status: e.target.value })}
              options={[
                { value: 'planning', label: '规划中' },
                { value: 'active', label: '进行中' },
                { value: 'completed', label: '已完成' },
                { value: 'on_hold', label: '暂停' },
              ]}
            />

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                项目描述
              </label>
              <textarea
                value={formData.description}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                placeholder="输入项目描述"
                rows={4}
                className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-blue-500"
              />
            </div>

            <div className="flex justify-end gap-3 pt-4">
              <Button type="button" variant="secondary" onClick={handleCloseModal}>
                取消
              </Button>
              <Button type="submit">
                {modalMode === 'create' ? '创建' : '保存'}
              </Button>
            </div>
          </form>
        </Modal>
      )}

      {/* View Modal */}
      {modalMode === 'view' && selectedProject && (
        <Modal
          isOpen={true}
          onClose={handleCloseModal}
          title="项目详情"
        >
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                项目名称
              </label>
              <p className="text-gray-900">{selectedProject.name}</p>
            </div>

            {selectedProject.category && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  产品类别
                </label>
                <p className="text-gray-900">{selectedProject.category}</p>
              </div>
            )}

            {selectedProject.target_market && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  目标市场
                </label>
                <p className="text-gray-900">{selectedProject.target_market}</p>
              </div>
            )}

            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                项目状态
              </label>
              <p className="text-gray-900">
                {selectedProject.status === 'planning' && '规划中'}
                {selectedProject.status === 'active' && '进行中'}
                {selectedProject.status === 'completed' && '已完成'}
                {selectedProject.status === 'on_hold' && '暂停'}
              </p>
            </div>

            {selectedProject.description && (
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">
                  项目描述
                </label>
                <p className="text-gray-900 whitespace-pre-wrap">
                  {selectedProject.description}
                </p>
              </div>
            )}

            <div className="pt-4 border-t border-gray-200">
              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <label className="block text-gray-600 mb-1">创建时间</label>
                  <p className="text-gray-900">{formatDate(selectedProject.created_at)}</p>
                </div>
                <div>
                  <label className="block text-gray-600 mb-1">更新时间</label>
                  <p className="text-gray-900">{formatDate(selectedProject.updated_at)}</p>
                </div>
              </div>
            </div>

            <div className="flex justify-end gap-3 pt-4">
              <Button variant="secondary" onClick={handleCloseModal}>
                关闭
              </Button>
              <Button onClick={() => {
                handleCloseModal()
                handleEditClick(selectedProject)
              }}>
                编辑
              </Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Delete Confirmation Modal */}
      {modalMode === 'delete' && selectedProject && (
        <Modal
          isOpen={true}
          onClose={handleCloseModal}
          title="确认删除"
        >
          <div className="space-y-4">
            <p className="text-gray-700">
              确定要删除项目 <strong>{selectedProject.name}</strong> 吗？
            </p>
            <p className="text-sm text-red-600">
              警告：删除项目将同时删除所有相关的分析、创新建议和文档，此操作不可恢复。
            </p>

            <div className="flex justify-end gap-3 pt-4">
              <Button variant="secondary" onClick={handleCloseModal}>
                取消
              </Button>
              <Button variant="danger" onClick={handleConfirmDelete}>
                确认删除
              </Button>
            </div>
          </div>
        </Modal>
      )}
    </div>
  )
}

export default ProjectsPage
