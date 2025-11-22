/**
 * Add to Favorite Button Component
 */
import React, { useState, useEffect } from 'react'
import { Button } from './Button'
import { useToast } from './Toast'
import { createFavorite, deleteFavorite, getAllFavorites } from '../services/favoriteService'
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
  const [isFavorited, setIsFavorited] = useState(false)
  const [favoriteId, setFavoriteId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const toast = useToast()

  // Check if already favorited on mount
  useEffect(() => {
    checkIfFavorited()
  }, [itemId, itemType])

  const checkIfFavorited = async () => {
    try {
      const response = await getAllFavorites({ item_type: itemType })
      const existing = response.favorites.find(
        f => f.item_id === itemId && f.item_type === itemType
      )
      if (existing) {
        setIsFavorited(true)
        setFavoriteId(existing.id)
      }
    } catch (error) {
      // Silently fail
      console.error('Failed to check favorite status:', error)
    }
  }

  const handleToggleFavorite = async () => {
    setIsLoading(true)
    try {
      if (isFavorited && favoriteId) {
        // Remove from favorites
        await deleteFavorite(favoriteId)
        setIsFavorited(false)
        setFavoriteId(null)
        toast.success('已取消收藏')
      } else {
        // Add to favorites
        const favorite: FavoriteCreate = {
          item_type: itemType,
          item_id: itemId,
          title: title,
          item_data: JSON.stringify(itemData)
        }
        
        const newFavorite = await createFavorite(favorite)
        setIsFavorited(true)
        setFavoriteId(newFavorite.id)
        toast.success('已添加到收藏')
      }
    } catch (error: any) {
      console.error('Failed to toggle favorite:', error)
      toast.error(isFavorited ? '取消收藏失败' : '添加收藏失败')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <Button
      onClick={handleToggleFavorite}
      disabled={isLoading}
      className={className}
      variant={isFavorited ? 'primary' : 'secondary'}
    >
      {isLoading ? (
        '处理中...'
      ) : isFavorited ? (
        <>⭐ 已收藏</>
      ) : (
        <>☆ 添加到收藏</>
      )}
    </Button>
  )
}
