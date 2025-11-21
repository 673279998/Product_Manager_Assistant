import React, { useState } from 'react'
import {
  Button,
  Input,
  Select,
  Loading,
  ErrorDisplay,
  Modal,
  ConfirmModal,
  useToast
} from '../components'

export const ComponentDemoPage: React.FC = () => {
  const [modalOpen, setModalOpen] = useState(false)
  const [confirmModalOpen, setConfirmModalOpen] = useState(false)
  const [inputValue, setInputValue] = useState('')
  const [selectValue, setSelectValue] = useState('')
  const toast = useToast()

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 mb-6">组件演示</h2>
        <p className="text-gray-600 mb-8">这是所有基础组件的演示页面</p>
      </div>

      {/* Buttons */}
      <section className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">按钮组件</h3>
        <div className="flex flex-wrap gap-4">
          <Button variant="primary">主要按钮</Button>
          <Button variant="secondary">次要按钮</Button>
          <Button variant="danger">危险按钮</Button>
          <Button variant="ghost">幽灵按钮</Button>
          <Button variant="primary" size="sm">小按钮</Button>
          <Button variant="primary" size="lg">大按钮</Button>
          <Button variant="primary" loading>加载中</Button>
          <Button variant="primary" disabled>禁用按钮</Button>
        </div>
      </section>

      {/* Inputs */}
      <section className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">输入框组件</h3>
        <div className="space-y-4 max-w-md">
          <Input
            label="普通输入框"
            placeholder="请输入内容"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
          />
          <Input
            label="带帮助文本"
            placeholder="请输入内容"
            helperText="这是帮助文本"
          />
          <Input
            label="错误状态"
            placeholder="请输入内容"
            error="这是错误提示"
          />
          <Input
            label="禁用状态"
            placeholder="禁用输入框"
            disabled
          />
        </div>
      </section>

      {/* Select */}
      <section className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">选择框组件</h3>
        <div className="space-y-4 max-w-md">
          <Select
            label="普通选择框"
            placeholder="请选择"
            options={[
              { value: '1', label: '选项1' },
              { value: '2', label: '选项2' },
              { value: '3', label: '选项3' }
            ]}
            value={selectValue}
            onChange={(e) => setSelectValue(e.target.value)}
          />
          <Select
            label="错误状态"
            placeholder="请选择"
            options={[
              { value: '1', label: '选项1' },
              { value: '2', label: '选项2' }
            ]}
            error="这是错误提示"
          />
        </div>
      </section>

      {/* Loading */}
      <section className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">加载组件</h3>
        <div className="flex gap-8 items-center">
          <Loading size="sm" />
          <Loading size="md" />
          <Loading size="lg" />
          <Loading size="md" text="加载中..." />
        </div>
      </section>

      {/* Error Display */}
      <section className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">错误显示组件</h3>
        <ErrorDisplay
          message="这是一个错误消息示例"
          onRetry={() => alert('重试')}
        />
      </section>

      {/* Modals */}
      <section className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">对话框组件</h3>
        <div className="flex gap-4">
          <Button onClick={() => setModalOpen(true)}>打开普通对话框</Button>
          <Button onClick={() => setConfirmModalOpen(true)} variant="danger">
            打开确认对话框
          </Button>
        </div>

        <Modal
          isOpen={modalOpen}
          onClose={() => setModalOpen(false)}
          title="对话框标题"
          footer={
            <>
              <Button variant="ghost" onClick={() => setModalOpen(false)}>
                取消
              </Button>
              <Button variant="primary" onClick={() => setModalOpen(false)}>
                确认
              </Button>
            </>
          }
        >
          <p className="text-gray-600">这是对话框的内容</p>
        </Modal>

        <ConfirmModal
          isOpen={confirmModalOpen}
          onClose={() => setConfirmModalOpen(false)}
          onConfirm={() => {
            alert('已确认')
            setConfirmModalOpen(false)
          }}
          title="确认操作"
          message="您确定要执行此操作吗？"
          variant="danger"
        />
      </section>

      {/* Toast */}
      <section className="bg-white p-6 rounded-lg shadow">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">通知组件</h3>
        <div className="flex flex-wrap gap-4">
          <Button onClick={() => toast.success('操作成功！')}>
            成功通知
          </Button>
          <Button onClick={() => toast.error('操作失败！')} variant="danger">
            错误通知
          </Button>
          <Button onClick={() => toast.warning('警告信息')} variant="secondary">
            警告通知
          </Button>
          <Button onClick={() => toast.info('提示信息')} variant="ghost">
            信息通知
          </Button>
        </div>
      </section>
    </div>
  )
}

export default ComponentDemoPage
