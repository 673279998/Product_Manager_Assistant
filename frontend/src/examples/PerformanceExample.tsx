/**
 * Performance Optimization Examples
 * Demonstrates how to use debounce, throttle, and virtual scrolling
 */
import React, { useState, useEffect } from 'react'
import { useDebounce, throttle } from '../utils/performance'
import { VirtualList } from '../components/VirtualList'
import { Input } from '../components/Input'

/**
 * Example 1: Debounced Search Input
 * Search API is only called 300ms after user stops typing
 */
export function DebouncedSearchExample() {
  const [searchTerm, setSearchTerm] = useState('')
  const [results, setResults] = useState<string[]>([])
  const debouncedSearch = useDebounce(searchTerm, 300)

  useEffect(() => {
    if (debouncedSearch) {
      // This only runs 300ms after user stops typing
      console.log('Searching for:', debouncedSearch)
      // Simulate API call
      setResults([
        `Result 1 for "${debouncedSearch}"`,
        `Result 2 for "${debouncedSearch}"`,
        `Result 3 for "${debouncedSearch}"`
      ])
    }
  }, [debouncedSearch])

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">Debounced Search</h3>
      <Input
        value={searchTerm}
        onChange={(e) => setSearchTerm(e.target.value)}
        placeholder="Type to search... (300ms debounce)"
      />
      <div className="text-sm text-gray-600">
        Search term: {searchTerm}
        <br />
        Debounced term: {debouncedSearch}
      </div>
      <div className="space-y-2">
        {results.map((result, i) => (
          <div key={i} className="p-2 bg-gray-100 rounded">
            {result}
          </div>
        ))}
      </div>
    </div>
  )
}

/**
 * Example 2: Throttled Scroll Handler
 * Scroll event handler is called at most once per 100ms
 */
export function ThrottledScrollExample() {
  const [scrollCount, setScrollCount] = useState(0)
  const [throttledCount, setThrottledCount] = useState(0)

  // Create throttled handler
  const handleThrottledScroll = React.useMemo(
    () =>
      throttle(() => {
        setThrottledCount((c) => c + 1)
      }, 100),
    []
  )

  const handleScroll = () => {
    setScrollCount((c) => c + 1)
    handleThrottledScroll()
  }

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">Throttled Scroll Handler</h3>
      <div
        className="h-64 overflow-auto border border-gray-300 rounded p-4"
        onScroll={handleScroll}
      >
        <div className="h-[1000px]">
          <p>Scroll this area to see the difference</p>
          <p className="mt-4">
            Raw scroll events: {scrollCount}
            <br />
            Throttled events (100ms): {throttledCount}
          </p>
          <p className="mt-4 text-sm text-gray-600">
            The throttled handler is called much less frequently, improving
            performance
          </p>
        </div>
      </div>
    </div>
  )
}

/**
 * Example 3: Virtual Scrolling for Large Lists
 * Only renders visible items for optimal performance
 */
export function VirtualScrollExample() {
  // Generate large dataset
  const items = React.useMemo(
    () =>
      Array.from({ length: 10000 }, (_, i) => ({
        id: i,
        title: `Item ${i + 1}`,
        description: `This is the description for item ${i + 1}`
      })),
    []
  )

  return (
    <div className="space-y-4">
      <h3 className="text-lg font-semibold">Virtual Scrolling</h3>
      <p className="text-sm text-gray-600">
        Rendering 10,000 items efficiently using virtual scrolling
      </p>
      <VirtualList
        items={items}
        itemHeight={80}
        containerHeight={400}
        overscan={5}
        className="border border-gray-300 rounded"
        renderItem={(item) => (
          <div className="p-4 border-b border-gray-200 hover:bg-gray-50">
            <div className="font-semibold">{item.title}</div>
            <div className="text-sm text-gray-600">{item.description}</div>
          </div>
        )}
      />
    </div>
  )
}

/**
 * Combined Performance Demo Page
 */
export function PerformanceExamplesPage() {
  return (
    <div className="container mx-auto p-6 space-y-8">
      <h1 className="text-3xl font-bold">Performance Optimization Examples</h1>
      
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
        <div className="bg-white p-6 rounded-lg shadow">
          <DebouncedSearchExample />
        </div>
        
        <div className="bg-white p-6 rounded-lg shadow">
          <ThrottledScrollExample />
        </div>
      </div>
      
      <div className="bg-white p-6 rounded-lg shadow">
        <VirtualScrollExample />
      </div>
      
      <div className="bg-blue-50 p-6 rounded-lg">
        <h3 className="text-lg font-semibold mb-2">Performance Tips</h3>
        <ul className="list-disc list-inside space-y-2 text-sm">
          <li>Use debounce for search inputs and auto-save (300-1000ms)</li>
          <li>Use throttle for scroll and resize handlers (100-200ms)</li>
          <li>Use virtual scrolling for lists with 100+ items</li>
          <li>Lazy load route components to reduce initial bundle size</li>
          <li>Configure React Query caching based on data volatility</li>
        </ul>
      </div>
    </div>
  )
}
