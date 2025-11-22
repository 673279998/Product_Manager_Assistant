/**
 * Add to Favorite Button Component
 */
import React, { useState } from 'react'
import { Button } from './Button'
import { useToast } from './Toast'
import { createFavorite } from '../services/favoriteService'
import type { FavoriteCreate } from '../types/favorite'

interface AddToFavoriteButtonProps {
  itemType: string
  itemId: string
  title: string
  itemData: any
  className?: string
}

export const AddToFavoriteButton: React.FC<AddToFavoriteButtonProps> = ({
  itemType,
  itemId,
  title,
  itemData,
  className
}) => {
  const [isSaving, setIsSaving] = useState(false)
  const toast = useToast()

  const handleAddToFavorite = async () => {
    setIsSaving(true)
    try {
      const favorite: FavoriteCreate = {
        item_type: itemType,
        item_id: itemId,
        title: title,
        item_data: JSON.stringify(itemData, null, 2)
      }
      
      await createFavorite(favorite)
      toast.success('已添加到收藏')
    } catch (error: any) {
      console.error('Failed to add to favorite:', error)
      toast.error('添加收藏失败')
    } finally {
      setIsSaving(false)
    }
  }

  return (
    <Button
      onClick={handleAddToFavorite}
      disabled={isSaving}
      className={className}
    >
      {isSaving ? '保存中...' : '⭐ 添加到收藏'}
    </Button>
  )
}
