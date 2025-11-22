/**
 * Favorite Detail View Component
 * Renders favorite items in a user-friendly format
 */
import React from 'react'
import { HistoryDetailView } from './HistoryDetailView'
import type { Favorite } from '../types/favorite'
import type { History } from '../types/history'

interface FavoriteDetailViewProps {
  favorite: Favorite
}

export const FavoriteDetailView: React.FC<FavoriteDetailViewProps> = ({ favorite }) => {
  if (!favorite.item_data) {
    return (
      <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
        <p className="text-sm text-yellow-800">
          该收藏没有保存完整的数据。这可能是旧版本创建的收藏。
        </p>
      </div>
    )
  }

  try {
    const itemData = JSON.parse(favorite.item_data)
    
    // Convert favorite to history format for reuse
    const historyFormat: History = {
      id: favorite.id,
      action_type: favorite.item_type,
      query: favorite.title,
      result_id: favorite.item_id,
      result_data: favorite.item_data,
      created_at: favorite.created_at,
    }
    
    return <HistoryDetailView history={historyFormat} />
  } catch (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-sm text-red-800">
          无法解析收藏数据
        </p>
      </div>
    )
  }
}
