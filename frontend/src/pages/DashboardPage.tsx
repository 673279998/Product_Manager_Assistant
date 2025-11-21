import React from 'react'

export const DashboardPage: React.FC = () => {
  return (
    <div>
      <h2 className="text-2xl font-bold text-gray-900 mb-6">仪表盘</h2>
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <div className="bg-white p-6 rounded-lg shadow">
          <h3 className="text-lg font-semibold text-gray-900 mb-2">欢迎使用</h3>
          <p className="text-gray-600">食品产品经理助手</p>
        </div>
      </div>
    </div>
  )
}
