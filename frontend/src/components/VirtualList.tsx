/**
 * VirtualList - Efficient rendering of large lists using virtual scrolling
 * Only renders visible items plus a buffer for smooth scrolling
 */
import React, { useState, useEffect, useRef, useCallback } from 'react'

interface VirtualListProps<T> {
  items: T[]
  itemHeight: number
  containerHeight: number
  renderItem: (item: T, index: number) => React.ReactNode
  overscan?: number // Number of items to render outside visible area
  className?: string
}

export function VirtualList<T>({
  items,
  itemHeight,
  containerHeight,
  renderItem,
  overscan = 3,
  className = ''
}: VirtualListProps<T>) {
  const [scrollTop, setScrollTop] = useState(0)
  const containerRef = useRef<HTMLDivElement>(null)

  // Calculate visible range
  const startIndex = Math.max(0, Math.floor(scrollTop / itemHeight) - overscan)
  const endIndex = Math.min(
    items.length - 1,
    Math.ceil((scrollTop + containerHeight) / itemHeight) + overscan
  )

  const visibleItems = items.slice(startIndex, endIndex + 1)
  const totalHeight = items.length * itemHeight
  const offsetY = startIndex * itemHeight

  const handleScroll = useCallback((e: React.UIEvent<HTMLDivElement>) => {
    setScrollTop(e.currentTarget.scrollTop)
  }, [])

  return (
    <div
      ref={containerRef}
      className={`overflow-auto ${className}`}
      style={{ height: containerHeight }}
      onScroll={handleScroll}
    >
      <div style={{ height: totalHeight, position: 'relative' }}>
        <div style={{ transform: `translateY(${offsetY}px)` }}>
          {visibleItems.map((item, index) => (
            <div key={startIndex + index} style={{ height: itemHeight }}>
              {renderItem(item, startIndex + index)}
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}

/**
 * Hook for virtual scrolling with dynamic item heights
 * More complex but handles variable height items
 */
interface UseVirtualScrollOptions {
  itemCount: number
  estimatedItemHeight: number
  containerHeight: number
  overscan?: number
}

interface VirtualItem {
  index: number
  start: number
  size: number
}

export function useVirtualScroll({
  itemCount,
  estimatedItemHeight,
  containerHeight,
  overscan = 3
}: UseVirtualScrollOptions) {
  const [scrollTop, setScrollTop] = useState(0)
  const [measuredHeights, setMeasuredHeights] = useState<Map<number, number>>(
    new Map()
  )

  const getItemHeight = useCallback(
    (index: number) => {
      return measuredHeights.get(index) ?? estimatedItemHeight
    },
    [measuredHeights, estimatedItemHeight]
  )

  const getItemOffset = useCallback(
    (index: number) => {
      let offset = 0
      for (let i = 0; i < index; i++) {
        offset += getItemHeight(i)
      }
      return offset
    },
    [getItemHeight]
  )

  const getTotalHeight = useCallback(() => {
    let height = 0
    for (let i = 0; i < itemCount; i++) {
      height += getItemHeight(i)
    }
    return height
  }, [itemCount, getItemHeight])

  const getVisibleRange = useCallback(() => {
    let startIndex = 0
    let endIndex = itemCount - 1
    let currentOffset = 0

    // Find start index
    for (let i = 0; i < itemCount; i++) {
      const height = getItemHeight(i)
      if (currentOffset + height > scrollTop) {
        startIndex = Math.max(0, i - overscan)
        break
      }
      currentOffset += height
    }

    // Find end index
    currentOffset = getItemOffset(startIndex)
    for (let i = startIndex; i < itemCount; i++) {
      const height = getItemHeight(i)
      if (currentOffset > scrollTop + containerHeight) {
        endIndex = Math.min(itemCount - 1, i + overscan)
        break
      }
      currentOffset += height
    }

    return { startIndex, endIndex }
  }, [scrollTop, containerHeight, itemCount, overscan, getItemHeight, getItemOffset])

  const measureItem = useCallback((index: number, height: number) => {
    setMeasuredHeights((prev) => {
      const next = new Map(prev)
      next.set(index, height)
      return next
    })
  }, [])

  const virtualItems: VirtualItem[] = []
  const { startIndex, endIndex } = getVisibleRange()

  for (let i = startIndex; i <= endIndex; i++) {
    virtualItems.push({
      index: i,
      start: getItemOffset(i),
      size: getItemHeight(i)
    })
  }

  return {
    virtualItems,
    totalHeight: getTotalHeight(),
    scrollTop,
    setScrollTop,
    measureItem
  }
}
