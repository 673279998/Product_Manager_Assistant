/**
 * HistoryPage - History and favorites management page
 */
import React, { useState, useEffect } from 'react'
// import { useNavigate } from 'react-router-dom' // Removed: not needed
import { Button } from '../components/Button'
import { Input } from '../components/Input'
import { Select } from '../components/Select'
import { Modal } from '../components/Modal'
import { Loading } from '../components/Loading'
import { Pagination } from '../components/Pagination'
import { useToast } from '../components/Toast'
import { shouldLogError } from '../utils/errorHandler'
import { HistoryDetailView } from '../components/HistoryDetailView'
import { FavoriteDetailView } from '../components/FavoriteDetailView'
import { AddToFavoriteButton } from '../components/AddToFavoriteButton'
import type { History } from '../types/history'
import type { Favorite, FavoriteFolder } from '../types/favorite'
import {
  getAllHistory,
  deleteHistoryRecord,
} from '../services/historyService'
import {
  getAllFavorites,
  deleteFavorite,
  getAllFavoriteFolders,
  createFavoriteFolder,
  deleteFavoriteFolder,
} from '../services/favoriteService'

type TabType = 'history' | 'favorites'
type ModalMode = 'createFolder' | 'deleteFolder' | 'deleteHistory' | 'deleteFavorite' | 'viewDetail' | 'viewFavoriteDetail' | null

export const HistoryPage: React.FC = () => {
  // const navigate = useNavigate() // Removed: not needed anymore
  const [activeTab, setActiveTab] = useState<TabType>('history')
  const [loading, setLoading] = useState(true)
  const toast = useToast()

  // History state
  const [historyRecords, setHistoryRecords] = useState<History[]>([])
  const [historySearch, setHistorySearch] = useState('')
  const [historyFilter, setHistoryFilter] = useState<string>('')
  const [historyPage, setHistoryPage] = useState(1)
  const [historyTotal, setHistoryTotal] = useState(0)
  const historyPageSize = 10

  // Favorites state
  const [favorites, setFavorites] = useState<Favorite[]>([])
  const [folders, setFolders] = useState<FavoriteFolder[]>([])
  const [selectedFolder, setSelectedFolder] = useState<string>('')
  const [favoriteTypeFilter, setFavoriteTypeFilter] = useState<string>('')
  const [favoritePage, setFavoritePage] = useState(1)
  const [favoriteTotal, setFavoriteTotal] = useState(0)
  const favoritePageSize = 10

  // Modal state
  const [modalMode, setModalMode] = useState<ModalMode>(null)
  const [selectedItem, setSelectedItem] = useState<History | Favorite | FavoriteFolder | null>(null)
  const [newFolderName, setNewFolderName] = useState('')
  const [modalSize, setModalSize] = useState<'normal' | 'large' | 'fullscreen'>('large')

  // Load data on mount and tab change
  useEffect(() => {
    if (activeTab === 'history') {
      loadHistory()
    } else {
      loadFavorites()
      loadFolders()
    }
  }, [activeTab, historyPage, historyFilter, favoritePage, selectedFolder, favoriteTypeFilter])

  const loadHistory = async () => {
    try {
      setLoading(true)
      const params: any = {
        limit: historyPageSize,
        offset: (historyPage - 1) * historyPageSize
      }
      if (historyFilter) params.action_type = historyFilter
      if (historySearch) params.search = historySearch
      
      const response = await getAllHistory(params)
      setHistoryRecords(response.history)
      setHistoryTotal(response.total || response.history.length)
    } catch (error: any) {
      // Don't show error for cancelled requests
      if (shouldLogError(error)) {
        toast.error('加载历史记录失败')
        console.error('Failed to load history:', error)
      }
    } finally {
      setLoading(false)
    }
  }

  const loadFavorites = async () => {
    try {
      setLoading(true)
      const params: any = {
        limit: favoritePageSize,
        offset: (favoritePage - 1) * favoritePageSize
      }
      if (selectedFolder) params.folder_id = selectedFolder
      if (favoriteTypeFilter) params.item_type = favoriteTypeFilter
      
      const response = await getAllFavorites(params)
      setFavorites(response.favorites)
      setFavoriteTotal(response.total || response.favorites.length)
    } catch (error: any) {
      // Don't show error for cancelled requests
      if (shouldLogError(error)) {
        toast.error('加载收藏失败')
        console.error('Failed to load favorites:', error)
      }
    } finally {
      setLoading(false)
    }
  }

  const loadFolders = async () => {
    try {
      const response = await getAllFavoriteFolders()
      setFolders(response.folders)
    } catch (error: any) {
      // Don't show error for cancelled requests
      if (shouldLogError(error)) {
        toast.error('加载收藏夹失败')
        console.error('Failed to load folders:', error)
      }
    }
  }

  const handleHistorySearch = () => {
    loadHistory()
  }

  const handleViewDetail = (record: History) => {
    setSelectedItem(record)
    setModalMode('viewDetail')
  }

  const handleViewFavoriteDetail = (favorite: Favorite) => {
    setSelectedItem(favorite)
    setModalMode('viewFavoriteDetail')
  }

  const handleDeleteHistory = async () => {
    if (!selectedItem) return

    try {
      await deleteHistoryRecord(selectedItem.id)
      toast.success('历史记录已删除')
      setModalMode(null)
      setSelectedItem(null)
      loadHistory()
    } catch (error) {
      toast.error('删除历史记录失败')
      console.error('Failed to delete history:', error)
    }
  }

  const handleDeleteFavorite = async () => {
    if (!selectedItem) return

    try {
      await deleteFavorite(selectedItem.id)
      toast.success('收藏已删除')
      setModalMode(null)
      setSelectedItem(null)
      loadFavorites()
    } catch (error) {
      toast.error('删除收藏失败')
      console.error('Failed to delete favorite:', error)
    }
  }

  const handleCreateFolder = async () => {
    if (!newFolderName.trim()) {
      toast.error('收藏夹名称不能为空')
      return
    }

    try {
      await createFavoriteFolder({ name: newFolderName })
      toast.success('收藏夹创建成功')
      setModalMode(null)
      setNewFolderName('')
      loadFolders()
    } catch (error) {
      toast.error('创建收藏夹失败')
      console.error('Failed to create folder:', error)
    }
  }

  const handleDeleteFolder = async () => {
    if (!selectedItem) return

    try {
      await deleteFavoriteFolder(selectedItem.id)
      toast.success('收藏夹已删除')
      setModalMode(null)
      setSelectedItem(null)
      if (selectedFolder === selectedItem.id) {
        setSelectedFolder('')
      }
      loadFolders()
      loadFavorites()
    } catch (error) {
      toast.error('删除收藏夹失败')
      console.error('Failed to delete folder:', error)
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

  const getActionTypeLabel = (actionType: string) => {
    const labels: Record<string, string> = {
      market_trends: '市场趋势分析',
      competitor: '竞品分析',
      consumer_insights: '消费者洞察',
      ingredient: '成分研究',
      innovation: '创新建议',
      document: '文档生成',
    }
    return labels[actionType] || actionType
  }

  const formatQuery = (query: string, actionType: string) => {
    if (!query) return '';
    
    // Try to parse as JSON
    try {
      if (query.trim().startsWith('{') || query.trim().startsWith('[')) {
        const data = JSON.parse(query);
        
        // If parsing succeeds and it's an object
        if (typeof data === 'object' && data !== null) {
          if (actionType === 'innovation') {
            const parts = [];
            if (data.product_category) parts.push(data.product_category);
            if (data.target_market) parts.push(data.target_market);
            if (data.innovation_type) {
              const typeMap: Record<string, string> = {
                'incremental': '渐进式',
                'disruptive': '颠覆式',
                'architectural': '架构创新',
                'radical': '激进创新'
              };
              parts.push(typeMap[data.innovation_type] || data.innovation_type);
            }
            if (parts.length > 0) return parts.join(' - ');
          }
          // Fallback for other JSON queries: try to show values
          return Object.values(data).filter(v => typeof v === 'string' || typeof v === 'number').slice(0, 3).join(' - ');
        }
      }
    } catch (e) {
      // Not JSON or parsing failed, ignore
    }
    
    return query;
  }

  const getItemTypeLabel = (itemType: string) => {
    const labels: Record<string, string> = {
      analysis: '分析报告',
      innovation: '创新建议',
      document: '文档',
    }
    return labels[itemType] || itemType
  }

  const renderHistoryTab = () => (
    <div className="space-y-6">
      {/* Search and Filter */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="md:col-span-2">
            <Input
              label="搜索历史记录"
              value={historySearch}
              onChange={(e) => setHistorySearch(e.target.value)}
              placeholder="输入关键词搜索"
              onKeyPress={(e) => {
                if (e.key === 'Enter') {
                  handleHistorySearch()
                }
              }}
            />
          </div>
          <div>
            <Select
              label="操作类型"
              value={historyFilter}
              onChange={(e) => {
                setHistoryFilter(e.target.value)
                setTimeout(() => loadHistory(), 0)
              }}
              options={[
                { value: '', label: '全部' },
                { value: 'market_trends', label: '市场趋势分析' },
                { value: 'competitor', label: '竞品分析' },
                { value: 'consumer_insights', label: '消费者洞察' },
                { value: 'ingredient', label: '成分研究' },
                { value: 'innovation', label: '创新建议' },
                { value: 'document', label: '文档生成' },
              ]}
            />
          </div>
        </div>
        <div className="mt-4">
          <Button onClick={handleHistorySearch}>搜索</Button>
        </div>
      </div>

      {/* History List */}
      <div className="bg-white rounded-lg shadow">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loading size="lg" />
          </div>
        ) : historyRecords.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-gray-400 text-6xl mb-4">📜</div>
            <h3 className="text-xl font-semibold text-gray-700 mb-2">暂无历史记录</h3>
            <p className="text-gray-500">您的搜索和分析历史将显示在这里</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {historyRecords.map((record) => (
              <div
                key={record.id}
                className="p-6 hover:bg-gray-50 transition-colors"
              >
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                        {getActionTypeLabel(record.action_type)}
                      </span>
                      <span className="text-sm text-gray-500">
                        {formatDate(record.created_at)}
                      </span>
                    </div>
                    {record.query && (
                      <p className="text-gray-900 font-medium mb-1">
                        {formatQuery(record.query, record.action_type)}
                      </p>
                    )}
                    {record.result_id && (
                      <p className="text-sm text-gray-500">
                        结果ID: {record.result_id}
                      </p>
                    )}
                  </div>
                  <div className="flex gap-2">
                    {record.result_data && (
                      <AddToFavoriteButton
                        itemType={record.action_type}
                        itemId={record.result_id || record.id}
                        title={formatQuery(record.query || '', record.action_type) || `${getActionTypeLabel(record.action_type)} - ${formatDate(record.created_at)}`}
                        itemData={JSON.parse(record.result_data)}
                        className="text-xs"
                      />
                    )}
                    <Button
                      size="sm"
                      onClick={() => handleViewDetail(record)}
                    >
                      查看详情
                    </Button>
                    <Button
                      variant="danger"
                      size="sm"
                      onClick={() => {
                        setSelectedItem(record)
                        setModalMode('deleteHistory')
                      }}
                    >
                      删除
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
        
        {/* Pagination */}
        {!loading && historyRecords.length > 0 && (
          <Pagination
            currentPage={historyPage}
            totalItems={historyTotal}
            pageSize={historyPageSize}
            onPageChange={(page) => {
              setHistoryPage(page)
              // Reload will be triggered by useEffect
            }}
          />
        )}
      </div>
    </div>
  )

  const renderFavoritesTab = () => (
    <div className="space-y-6">
      {/* Folder Management */}
      <div className="bg-white rounded-lg shadow p-6">
        <div className="flex justify-between items-center mb-4">
          <h3 className="text-lg font-semibold text-gray-900">收藏夹管理</h3>
          <Button
            size="sm"
            onClick={() => setModalMode('createFolder')}
          >
            创建收藏夹
          </Button>
        </div>
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => {
              setSelectedFolder('')
              setTimeout(() => loadFavorites(), 0)
            }}
            className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
              selectedFolder === ''
                ? 'bg-blue-600 text-white'
                : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
            }`}
          >
            全部收藏
          </button>
          {folders.map((folder) => (
            <div key={folder.id} className="relative group">
              <button
                onClick={() => {
                  setSelectedFolder(folder.id)
                  setTimeout(() => loadFavorites(), 0)
                }}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  selectedFolder === folder.id
                    ? 'bg-blue-600 text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
              >
                📁 {folder.name}
              </button>
              <button
                onClick={() => {
                  setSelectedItem(folder)
                  setModalMode('deleteFolder')
                }}
                className="absolute -top-2 -right-2 hidden group-hover:block bg-red-500 text-white rounded-full w-5 h-5 text-xs hover:bg-red-600"
              >
                ×
              </button>
            </div>
          ))}
        </div>
      </div>

      {/* Filter */}
      <div className="bg-white rounded-lg shadow p-6">
        <Select
          label="收藏类型"
          value={favoriteTypeFilter}
          onChange={(e) => {
            setFavoriteTypeFilter(e.target.value)
            setTimeout(() => loadFavorites(), 0)
          }}
          options={[
            { value: '', label: '全部' },
            { value: 'analysis', label: '分析报告' },
            { value: 'innovation', label: '创新建议' },
            { value: 'document', label: '文档' },
          ]}
        />
      </div>

      {/* Favorites List */}
      <div className="bg-white rounded-lg shadow">
        {loading ? (
          <div className="flex items-center justify-center py-12">
            <Loading size="lg" />
          </div>
        ) : favorites.length === 0 ? (
          <div className="text-center py-12">
            <div className="text-gray-400 text-6xl mb-4">⭐</div>
            <h3 className="text-xl font-semibold text-gray-700 mb-2">暂无收藏</h3>
            <p className="text-gray-500">收藏重要的分析结果和文档</p>
          </div>
        ) : (
          <div className="divide-y divide-gray-200">
            {favorites.map((favorite) => (
              <div
                key={favorite.id}
                className="p-6 hover:bg-gray-50 transition-colors"
              >
                <div className="flex justify-between items-start">
                  <div className="flex-1">
                    <div className="flex items-center gap-3 mb-2">
                      <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-yellow-100 text-yellow-800">
                        {getItemTypeLabel(favorite.item_type)}
                      </span>
                      {favorite.folder_id && (
                        <span className="text-sm text-gray-500">
                          📁 {folders.find(f => f.id === favorite.folder_id)?.name || '未知收藏夹'}
                        </span>
                      )}
                      <span className="text-sm text-gray-500">
                        {formatDate(favorite.created_at)}
                      </span>
                    </div>
                    <p className="text-gray-900 font-medium mb-1">
                      {favorite.title}
                    </p>
                    <p className="text-sm text-gray-500">
                      项目ID: {favorite.item_id}
                    </p>
                  </div>
                  <div className="flex gap-2">
                    <Button
                      size="sm"
                      onClick={() => handleViewFavoriteDetail(favorite)}
                    >
                      查看详情
                    </Button>
                    <Button
                      variant="danger"
                      size="sm"
                      onClick={() => {
                        setSelectedItem(favorite)
                        setModalMode('deleteFavorite')
                      }}
                    >
                      删除
                    </Button>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
        
        {/* Pagination */}
        {!loading && favorites.length > 0 && (
          <Pagination
            currentPage={favoritePage}
            totalItems={favoriteTotal}
            pageSize={favoritePageSize}
            onPageChange={(page) => {
              setFavoritePage(page)
              // Reload will be triggered by useEffect
            }}
          />
        )}
      </div>
    </div>
  )

  return (
    <div className="container mx-auto px-4 py-8">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">历史记录与收藏</h1>
        <p className="text-gray-600 mt-2">查看您的搜索历史和收藏的内容</p>
      </div>

      {/* Tabs */}
      <div className="mb-6">
        <div className="border-b border-gray-200">
          <nav className="-mb-px flex space-x-8">
            <button
              onClick={() => setActiveTab('history')}
              className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === 'history'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              📜 历史记录
            </button>
            <button
              onClick={() => setActiveTab('favorites')}
              className={`py-4 px-1 border-b-2 font-medium text-sm transition-colors ${
                activeTab === 'favorites'
                  ? 'border-blue-500 text-blue-600'
                  : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
              }`}
            >
              ⭐ 收藏
            </button>
          </nav>
        </div>
      </div>

      {/* Tab Content */}
      {activeTab === 'history' ? renderHistoryTab() : renderFavoritesTab()}

      {/* Create Folder Modal */}
      {modalMode === 'createFolder' && (
        <Modal
          isOpen={true}
          onClose={() => {
            setModalMode(null)
            setNewFolderName('')
          }}
          title="创建收藏夹"
        >
          <div className="space-y-4">
            <Input
              label="收藏夹名称"
              value={newFolderName}
              onChange={(e) => setNewFolderName(e.target.value)}
              placeholder="输入收藏夹名称"
              required
            />
            <div className="flex justify-end gap-3 pt-4">
              <Button
                variant="secondary"
                onClick={() => {
                  setModalMode(null)
                  setNewFolderName('')
                }}
              >
                取消
              </Button>
              <Button onClick={handleCreateFolder}>创建</Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Delete Folder Modal */}
      {modalMode === 'deleteFolder' && selectedItem && (
        <Modal
          isOpen={true}
          onClose={() => {
            setModalMode(null)
            setSelectedItem(null)
          }}
          title="确认删除"
        >
          <div className="space-y-4">
            <p className="text-gray-700">
              确定要删除收藏夹 <strong>{(selectedItem as FavoriteFolder).name}</strong> 吗？
            </p>
            <p className="text-sm text-gray-600">
              注意：删除收藏夹不会删除其中的收藏项，收藏项将移至"全部收藏"。
            </p>
            <div className="flex justify-end gap-3 pt-4">
              <Button
                variant="secondary"
                onClick={() => {
                  setModalMode(null)
                  setSelectedItem(null)
                }}
              >
                取消
              </Button>
              <Button variant="danger" onClick={handleDeleteFolder}>
                确认删除
              </Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Delete History Modal */}
      {modalMode === 'deleteHistory' && selectedItem && (
        <Modal
          isOpen={true}
          onClose={() => {
            setModalMode(null)
            setSelectedItem(null)
          }}
          title="确认删除"
        >
          <div className="space-y-4">
            <p className="text-gray-700">确定要删除这条历史记录吗？</p>
            <div className="flex justify-end gap-3 pt-4">
              <Button
                variant="secondary"
                onClick={() => {
                  setModalMode(null)
                  setSelectedItem(null)
                }}
              >
                取消
              </Button>
              <Button variant="danger" onClick={handleDeleteHistory}>
                确认删除
              </Button>
            </div>
          </div>
        </Modal>
      )}

      {/* Delete Favorite Modal */}
      {modalMode === 'deleteFavorite' && selectedItem && (
        <Modal
          isOpen={true}
          onClose={() => {
            setModalMode(null)
            setSelectedItem(null)
          }}
          title="确认删除"
        >
          <div className="space-y-4">
            <p className="text-gray-700">
              确定要删除收藏 <strong>{(selectedItem as Favorite).title}</strong> 吗？
            </p>
            <div className="flex justify-end gap-3 pt-4">
              <Button
                variant="secondary"
                onClick={() => {
                  setModalMode(null)
                  setSelectedItem(null)
                }}
              >
                取消
              </Button>
              <Button variant="danger" onClick={handleDeleteFavorite}>
                确认删除
              </Button>
            </div>
          </div>
        </Modal>
      )}

      {/* View Detail Modal */}
      {modalMode === 'viewDetail' && selectedItem && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex items-center justify-center min-h-screen px-4 pt-4 pb-20 text-center sm:block sm:p-0">
            {/* Background overlay */}
            <div 
              className="fixed inset-0 transition-opacity bg-gray-500 bg-opacity-75"
              onClick={() => {
                setModalMode(null)
                setSelectedItem(null)
              }}
            />

            {/* Modal panel */}
            <div 
              className={`inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle ${
                modalSize === 'fullscreen' 
                  ? 'w-screen h-screen max-w-none max-h-none m-0 rounded-none' 
                  : modalSize === 'large'
                  ? 'sm:max-w-6xl sm:w-full max-h-[90vh]'
                  : 'sm:max-w-3xl sm:w-full max-h-[80vh]'
              }`}
            >
              {/* Header */}
              <div className="bg-gradient-to-r from-blue-600 to-blue-700 px-6 py-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold text-white">
                    📋 历史记录详情
                  </h3>
                  <div className="flex items-center gap-2">
                    {/* Size toggle buttons */}
                    <div className="flex gap-1 bg-white/20 rounded-lg p-1">
                      <button
                        onClick={() => setModalSize('normal')}
                        className={`px-3 py-1 text-xs rounded transition-colors ${
                          modalSize === 'normal' 
                            ? 'bg-white text-blue-700 font-medium' 
                            : 'text-white hover:bg-white/30'
                        }`}
                        title="正常大小"
                      >
                        📱
                      </button>
                      <button
                        onClick={() => setModalSize('large')}
                        className={`px-3 py-1 text-xs rounded transition-colors ${
                          modalSize === 'large' 
                            ? 'bg-white text-blue-700 font-medium' 
                            : 'text-white hover:bg-white/30'
                        }`}
                        title="大窗口"
                      >
                        💻
                      </button>
                      <button
                        onClick={() => setModalSize('fullscreen')}
                        className={`px-3 py-1 text-xs rounded transition-colors ${
                          modalSize === 'fullscreen' 
                            ? 'bg-white text-blue-700 font-medium' 
                            : 'text-white hover:bg-white/30'
                        }`}
                        title="全屏"
                      >
                        🖥️
                      </button>
                    </div>
                    <button
                      onClick={() => {
                        setModalMode(null)
                        setSelectedItem(null)
                      }}
                      className="text-white hover:bg-white/20 rounded-lg p-2 transition-colors"
                    >
                      ✕
                    </button>
                  </div>
                </div>
              </div>

              {/* Content */}
              <div className={`overflow-y-auto ${modalSize === 'fullscreen' ? 'h-[calc(100vh-140px)]' : 'max-h-[calc(90vh-140px)]'}`}>
                <div className="px-6 py-4 space-y-4">
                  <div className="bg-gray-50 rounded-lg p-4 space-y-3">
                    <div className="flex items-center gap-3">
                      <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-blue-100 text-blue-800">
                        {getActionTypeLabel((selectedItem as History).action_type)}
                      </span>
                      <span className="text-sm text-gray-500">
                        {formatDate((selectedItem as History).created_at)}
                      </span>
                    </div>
                    
                    {(selectedItem as History).query && (
                      <div>
                        <p className="text-sm font-medium text-gray-600">查询内容：</p>
                        <p className="text-gray-900">{(selectedItem as History).query}</p>
                      </div>
                    )}
                  </div>
                  
                  <div className="border-t pt-4">
                    <HistoryDetailView history={selectedItem as History} />
                  </div>
                </div>
              </div>

              {/* Footer */}
              <div className="bg-gray-50 px-6 py-4 border-t border-gray-200">
                <div className="flex justify-end gap-3">
                  <Button
                    variant="secondary"
                    onClick={() => {
                      setModalMode(null)
                      setSelectedItem(null)
                      setModalSize('large')
                    }}
                  >
                    关闭
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* View Favorite Detail Modal */}
      {modalMode === 'viewFavoriteDetail' && selectedItem && (
        <div className="fixed inset-0 z-50 overflow-y-auto">
          <div className="flex items-center justify-center min-h-screen px-4 pt-4 pb-20 text-center sm:block sm:p-0">
            {/* Background overlay */}
            <div 
              className="fixed inset-0 transition-opacity bg-gray-500 bg-opacity-75"
              onClick={() => {
                setModalMode(null)
                setSelectedItem(null)
              }}
            />

            {/* Modal panel */}
            <div 
              className={`inline-block align-bottom bg-white rounded-lg text-left overflow-hidden shadow-xl transform transition-all sm:my-8 sm:align-middle ${
                modalSize === 'fullscreen' 
                  ? 'w-screen h-screen max-w-none max-h-none m-0 rounded-none' 
                  : modalSize === 'large'
                  ? 'sm:max-w-6xl sm:w-full max-h-[90vh]'
                  : 'sm:max-w-3xl sm:w-full max-h-[80vh]'
              }`}
            >
              {/* Header */}
              <div className="bg-gradient-to-r from-yellow-600 to-orange-600 px-6 py-4">
                <div className="flex items-center justify-between">
                  <h3 className="text-lg font-semibold text-white">
                    ⭐ 收藏详情
                  </h3>
                  <div className="flex items-center gap-2">
                    {/* Size toggle buttons */}
                    <div className="flex gap-1 bg-white/20 rounded-lg p-1">
                      <button
                        onClick={() => setModalSize('normal')}
                        className={`px-3 py-1 text-xs rounded transition-colors ${
                          modalSize === 'normal' 
                            ? 'bg-white text-orange-700 font-medium' 
                            : 'text-white hover:bg-white/30'
                        }`}
                        title="正常大小"
                      >
                        📱
                      </button>
                      <button
                        onClick={() => setModalSize('large')}
                        className={`px-3 py-1 text-xs rounded transition-colors ${
                          modalSize === 'large' 
                            ? 'bg-white text-orange-700 font-medium' 
                            : 'text-white hover:bg-white/30'
                        }`}
                        title="大窗口"
                      >
                        💻
                      </button>
                      <button
                        onClick={() => setModalSize('fullscreen')}
                        className={`px-3 py-1 text-xs rounded transition-colors ${
                          modalSize === 'fullscreen' 
                            ? 'bg-white text-orange-700 font-medium' 
                            : 'text-white hover:bg-white/30'
                        }`}
                        title="全屏"
                      >
                        🖥️
                      </button>
                    </div>
                    <button
                      onClick={() => {
                        setModalMode(null)
                        setSelectedItem(null)
                      }}
                      className="text-white hover:bg-white/20 rounded-lg p-2 transition-colors"
                    >
                      ✕
                    </button>
                  </div>
                </div>
              </div>

              {/* Content */}
              <div className={`overflow-y-auto ${modalSize === 'fullscreen' ? 'h-[calc(100vh-140px)]' : 'max-h-[calc(90vh-140px)]'}`}>
                <div className="px-6 py-4 space-y-4">
                  <div className="bg-yellow-50 rounded-lg p-4 space-y-3">
                    <div className="flex items-center gap-3">
                      <span className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-yellow-100 text-yellow-800">
                        {getItemTypeLabel((selectedItem as Favorite).item_type)}
                      </span>
                      <span className="text-sm text-gray-500">
                        {formatDate((selectedItem as Favorite).created_at)}
                      </span>
                    </div>
                    
                    <div>
                      <p className="text-sm font-medium text-gray-600">收藏标题：</p>
                      <p className="text-gray-900">{(selectedItem as Favorite).title}</p>
                    </div>
                  </div>
                  
                  <div className="border-t pt-4">
                    <FavoriteDetailView favorite={selectedItem as Favorite} />
                  </div>
                </div>
              </div>

              {/* Footer */}
              <div className="bg-gray-50 px-6 py-4 border-t border-gray-200">
                <div className="flex justify-end gap-3">
                  <Button
                    variant="secondary"
                    onClick={() => {
                      setModalMode(null)
                      setSelectedItem(null)
                      setModalSize('large')
                    }}
                  >
                    关闭
                  </Button>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  )
}

export default HistoryPage
