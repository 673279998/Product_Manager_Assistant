# 基础组件文档

本目录包含食品产品经理助手应用的所有基础UI组件。

## 组件列表

### Button (按钮)
可复用的按钮组件，支持多种样式和状态。

**Props:**
- `variant`: 'primary' | 'secondary' | 'danger' | 'ghost' - 按钮样式
- `size`: 'sm' | 'md' | 'lg' - 按钮大小
- `loading`: boolean - 加载状态
- `disabled`: boolean - 禁用状态

**使用示例:**
```tsx
<Button variant="primary" onClick={handleClick}>
  点击我
</Button>
```

### Input (输入框)
带标签和错误提示的输入框组件。

**Props:**
- `label`: string - 输入框标签
- `error`: string - 错误提示信息
- `helperText`: string - 帮助文本

**使用示例:**
```tsx
<Input
  label="用户名"
  placeholder="请输入用户名"
  error={errors.username}
  value={username}
  onChange={(e) => setUsername(e.target.value)}
/>
```

### Select (选择框)
下拉选择框组件。

**Props:**
- `label`: string - 选择框标签
- `error`: string - 错误提示信息
- `options`: Array<{value: string, label: string}> - 选项列表
- `placeholder`: string - 占位符

**使用示例:**
```tsx
<Select
  label="类别"
  placeholder="请选择类别"
  options={[
    { value: '1', label: '零食' },
    { value: '2', label: '饮料' }
  ]}
  value={category}
  onChange={(e) => setCategory(e.target.value)}
/>
```

### Loading (加载指示器)
显示加载状态的组件。

**Props:**
- `size`: 'sm' | 'md' | 'lg' - 加载器大小
- `text`: string - 加载文本
- `fullScreen`: boolean - 是否全屏显示

**使用示例:**
```tsx
<Loading size="md" text="加载中..." />
```

### ErrorDisplay (错误显示)
显示错误信息的组件。

**Props:**
- `title`: string - 错误标题
- `message`: string - 错误消息
- `onRetry`: () => void - 重试回调
- `fullScreen`: boolean - 是否全屏显示

**使用示例:**
```tsx
<ErrorDisplay
  message="加载失败，请重试"
  onRetry={handleRetry}
/>
```

### Modal (对话框)
模态对话框组件。

**Props:**
- `isOpen`: boolean - 是否打开
- `onClose`: () => void - 关闭回调
- `title`: string - 对话框标题
- `children`: ReactNode - 对话框内容
- `footer`: ReactNode - 对话框底部
- `size`: 'sm' | 'md' | 'lg' | 'xl' - 对话框大小

**使用示例:**
```tsx
<Modal
  isOpen={isOpen}
  onClose={() => setIsOpen(false)}
  title="确认操作"
  footer={
    <>
      <Button variant="ghost" onClick={() => setIsOpen(false)}>取消</Button>
      <Button variant="primary" onClick={handleConfirm}>确认</Button>
    </>
  }
>
  <p>确定要执行此操作吗？</p>
</Modal>
```

### ConfirmModal (确认对话框)
预配置的确认对话框组件。

**Props:**
- `isOpen`: boolean - 是否打开
- `onClose`: () => void - 关闭回调
- `onConfirm`: () => void - 确认回调
- `title`: string - 标题
- `message`: string - 消息
- `confirmText`: string - 确认按钮文本
- `cancelText`: string - 取消按钮文本
- `variant`: 'danger' | 'primary' - 确认按钮样式

**使用示例:**
```tsx
<ConfirmModal
  isOpen={isOpen}
  onClose={() => setIsOpen(false)}
  onConfirm={handleDelete}
  title="删除确认"
  message="确定要删除这个项目吗？此操作不可撤销。"
  variant="danger"
/>
```

### Toast (通知)
全局通知组件，使用Zustand管理状态。

**使用方法:**
```tsx
import { useToast } from '../components'

function MyComponent() {
  const toast = useToast()
  
  const handleSuccess = () => {
    toast.success('操作成功！')
  }
  
  const handleError = () => {
    toast.error('操作失败！')
  }
  
  return (
    <div>
      <Button onClick={handleSuccess}>成功</Button>
      <Button onClick={handleError}>失败</Button>
    </div>
  )
}
```

**Toast方法:**
- `toast.success(message, duration?)` - 成功通知
- `toast.error(message, duration?)` - 错误通知
- `toast.warning(message, duration?)` - 警告通知
- `toast.info(message, duration?)` - 信息通知

### Layout (布局)
应用主布局组件，包含导航栏和侧边栏。

**使用示例:**
```tsx
<Layout>
  <YourPageContent />
</Layout>
```

## 组件演示

访问 `/demo` 路由可以查看所有组件的演示页面。

## 样式说明

所有组件使用TailwindCSS进行样式设计，遵循以下设计原则：
- 一致的颜色方案（蓝色主题）
- 清晰的视觉层次
- 良好的可访问性
- 响应式设计
