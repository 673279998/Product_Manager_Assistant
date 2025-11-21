/**
 * DashboardPage - Main dashboard with overview and quick actions
 */
import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { Button } from '../components/Button'
import { Loading } from '../components/Loading'
import { useToast } from '../components/Toast'
import { getAllProjects } from '../services/projectService'
import { getAllHistory } from '../services/historyService'
import { shouldLogError } from '../utils/errorHandler'
import type { Project } from '../types/project'
import type { History } from '../types/history'

interface DashboardStats {
  totalProjects: number
  activeProjects: number
  totalAnalyses: number
  recentActivities: number
}

export const DashboardPage: React.FC = () => {
  const navigate = useNavigate()
  const toast = useToast()
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState<DashboardStats>({
    totalProjects: 0,
    activeProjects: 0,
    totalAnalyses: 0,
    recentActivities: 0
  })
  const [recentProjects, setRecentProjects] = useState<Project[]>([])
  const [recentHistory, setRecentHistory] = useState<History[]>([])

  useEffect(() => {
    loadDashboardData()
  }, [])

  const loadDashboardData = async () => {
    try {
      setLoading(true)
      
      // Load projects
      const projectsResponse = await getAllProjects()
      const projects = projectsResponse?.projects || []
      
      // Load history
      const historyResponse = await getAllHistory({ limit: 5 })
      const history = historyResponse?.history || []
      
      // Calculate statistics
      const activeProjects = projects.filter(p => p.status === 'active').length
      const analysisCount = history.filter(h => 
        h.action_type === 'market_trends' || 
        h.action_type === 'competitor' || 
        h.action_type === 'consumer_insights' || 
        h.action_type === 'ingredient'
      ).length
      
      setStats({
        totalProjects: projects.length,
        activeProjects: activeProjects,
        totalAnalyses: analysisCount,
        recentActivities: history.length
      })
      
      // Get recent projects (sorted by updated_at)
      const sortedProjects = [...projects].sort((a, b) => 
        new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime()
      )
      setRecentProjects(sortedProjects.slice(0, 3))
      
      setRecentHistory(history)
    } catch (error: any) {
      if (shouldLogError(error)) {
        console.error('Failed to load dashboard data:', error)
      }
      toast.error(error)
    } finally {
      setLoading(false)
    }
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    const now = new Date()
    const diffMs = now.getTime() - date.getTime()
    const diffMins = Math.floor(diffMs / 60000)
    const diffHours = Math.floor(diffMs / 3600000)
    const diffDays = Math.floor(diffMs / 86400000)

    if (diffMins < 1) return '刚刚'
    if (diffMins < 60) return `${diffMins}分钟前`
    if (diffHours < 24) return `${diffHours}小时前`
    if (diffDays < 7) return `${diffDays}天前`
    
    return date.toLocaleDateString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit'
    })
  }

  const getActionTypeLabel = (actionType: string) => {
    const labels: Record<string, string> = {
      market_trends: '市场趋势分析',
      competitor: '竞品分析',
      consumer_insights: '消费者洞察',
      ingredient: '成分研究',
      innovation: '创新建议',
      document: '文档生成'
    }
    return labels[actionType] || actionType
  }

  const getActionTypeIcon = (actionType: string) => {
    const icons: Record<string, string> = {
      market_trends: '📈',
      competitor: '🔍',
      consumer_insights: '👥',
      ingredient: '🧪',
      innovation: '💡',
      document: '📄'
    }
    return icons[actionType] || '📋'
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-screen">
        <Loading size="lg" />
      </div>
    )
  }

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-3xl font-bold text-gray-900">仪表盘</h1>
        <p className="text-gray-600 mt-2">欢迎使用食品产品经理助手</p>
      </div>

      {/* Statistics Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">总项目数</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{stats.totalProjects}</p>
            </div>
            <div className="text-4xl">📁</div>
          </div>
          <div className="mt-4">
            <span className="text-sm text-gray-500">
              {stats.activeProjects} 个进行中
            </span>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">分析次数</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{stats.totalAnalyses}</p>
            </div>
            <div className="text-4xl">📊</div>
          </div>
          <div className="mt-4">
            <span className="text-sm text-gray-500">
              历史分析记录
            </span>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">最近活动</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{stats.recentActivities}</p>
            </div>
            <div className="text-4xl">⚡</div>
          </div>
          <div className="mt-4">
            <span className="text-sm text-gray-500">
              最近操作记录
            </span>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm font-medium text-gray-600">活跃项目</p>
              <p className="text-3xl font-bold text-gray-900 mt-2">{stats.activeProjects}</p>
            </div>
            <div className="text-4xl">🚀</div>
          </div>
          <div className="mt-4">
            <span className="text-sm text-gray-500">
              正在进行的项目
            </span>
          </div>
        </div>
      </div>

      {/* Quick Actions */}
      <div className="bg-white rounded-lg shadow p-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">快速操作</h2>
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <button
            onClick={() => navigate('/projects')}
            className="flex flex-col items-center justify-center p-6 border-2 border-gray-200 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors"
          >
            <div className="text-4xl mb-2">➕</div>
            <span className="text-sm font-medium text-gray-700">创建项目</span>
          </button>

          <button
            onClick={() => navigate('/analysis')}
            className="flex flex-col items-center justify-center p-6 border-2 border-gray-200 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors"
          >
            <div className="text-4xl mb-2">📈</div>
            <span className="text-sm font-medium text-gray-700">市场分析</span>
          </button>

          <button
            onClick={() => navigate('/innovation')}
            className="flex flex-col items-center justify-center p-6 border-2 border-gray-200 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors"
          >
            <div className="text-4xl mb-2">💡</div>
            <span className="text-sm font-medium text-gray-700">创新建议</span>
          </button>

          <button
            onClick={() => navigate('/documents')}
            className="flex flex-col items-center justify-center p-6 border-2 border-gray-200 rounded-lg hover:border-blue-500 hover:bg-blue-50 transition-colors"
          >
            <div className="text-4xl mb-2">📄</div>
            <span className="text-sm font-medium text-gray-700">生成文档</span>
          </button>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recent Projects */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">最近项目</h2>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => navigate('/projects')}
            >
              查看全部
            </Button>
          </div>

          {recentProjects.length === 0 ? (
            <div className="text-center py-8">
              <div className="text-gray-400 text-4xl mb-2">📁</div>
              <p className="text-gray-500 text-sm">暂无项目</p>
              <Button
                size="sm"
                onClick={() => navigate('/projects')}
                className="mt-4"
              >
                创建第一个项目
              </Button>
            </div>
          ) : (
            <div className="space-y-4">
              {recentProjects.map((project) => (
                <div
                  key={project.id}
                  className="border border-gray-200 rounded-lg p-4 hover:border-blue-300 hover:shadow-sm transition-all cursor-pointer"
                  onClick={() => navigate('/projects')}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <h3 className="font-semibold text-gray-900">{project.name}</h3>
                      {project.category && (
                        <p className="text-sm text-gray-600 mt-1">
                          {project.category}
                          {project.target_market && ` · ${project.target_market}`}
                        </p>
                      )}
                      <div className="flex items-center gap-2 mt-2">
                        <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${
                          project.status === 'active' ? 'bg-green-100 text-green-800' :
                          project.status === 'planning' ? 'bg-blue-100 text-blue-800' :
                          project.status === 'completed' ? 'bg-gray-100 text-gray-800' :
                          'bg-yellow-100 text-yellow-800'
                        }`}>
                          {project.status === 'planning' && '规划中'}
                          {project.status === 'active' && '进行中'}
                          {project.status === 'completed' && '已完成'}
                          {project.status === 'on_hold' && '暂停'}
                        </span>
                        <span className="text-xs text-gray-500">
                          {formatDate(project.updated_at)}
                        </span>
                      </div>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Recent Activities */}
        <div className="bg-white rounded-lg shadow p-6">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-xl font-semibold text-gray-900">最近活动</h2>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => navigate('/history')}
            >
              查看全部
            </Button>
          </div>

          {recentHistory.length === 0 ? (
            <div className="text-center py-8">
              <div className="text-gray-400 text-4xl mb-2">📋</div>
              <p className="text-gray-500 text-sm">暂无活动记录</p>
              <Button
                size="sm"
                onClick={() => navigate('/analysis')}
                className="mt-4"
              >
                开始分析
              </Button>
            </div>
          ) : (
            <div className="space-y-3">
              {recentHistory.map((item) => (
                <div
                  key={item.id}
                  className="flex items-start gap-3 p-3 border border-gray-200 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  <div className="text-2xl flex-shrink-0">
                    {getActionTypeIcon(item.action_type)}
                  </div>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-gray-900">
                      {getActionTypeLabel(item.action_type)}
                    </p>
                    {item.query && (
                      <p className="text-sm text-gray-600 truncate mt-1">
                        {item.query}
                      </p>
                    )}
                    <p className="text-xs text-gray-500 mt-1">
                      {formatDate(item.created_at)}
                    </p>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {/* Getting Started Guide (shown when no projects) */}
      {stats.totalProjects === 0 && (
        <div className="bg-gradient-to-r from-blue-50 to-indigo-50 rounded-lg shadow p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">开始使用</h2>
          <p className="text-gray-700 mb-6">
            欢迎使用食品产品经理助手！让我们开始您的第一个产品项目：
          </p>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-white rounded-lg p-4">
              <div className="text-3xl mb-2">1️⃣</div>
              <h3 className="font-semibold text-gray-900 mb-2">创建项目</h3>
              <p className="text-sm text-gray-600">
                创建您的第一个产品项目，设置基本信息和目标市场
              </p>
            </div>
            <div className="bg-white rounded-lg p-4">
              <div className="text-3xl mb-2">2️⃣</div>
              <h3 className="font-semibold text-gray-900 mb-2">进行分析</h3>
              <p className="text-sm text-gray-600">
                使用 AI 工具进行市场分析、竞品研究和消费者洞察
              </p>
            </div>
            <div className="bg-white rounded-lg p-4">
              <div className="text-3xl mb-2">3️⃣</div>
              <h3 className="font-semibold text-gray-900 mb-2">生成文档</h3>
              <p className="text-sm text-gray-600">
                基于分析结果生成专业的产品文档和报告
              </p>
            </div>
          </div>
          <div className="mt-6">
            <Button onClick={() => navigate('/projects')}>
              创建第一个项目
            </Button>
          </div>
        </div>
      )}
    </div>
  )
}

export default DashboardPage
