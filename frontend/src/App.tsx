import { BrowserRouter as Router, Routes, Route } from 'react-router-dom'
import { QueryClientProvider } from '@tanstack/react-query'
import { Layout, ToastContainer, ErrorBoundary } from './components'
import {
  DashboardPage,
  ProjectsPage,
  AnalysisPage,
  InnovationPage,
  DocumentsPage,
  HistoryPage,
  SettingsPage,
  ErrorHandlingDemoPage
} from './pages'
import { ComponentDemoPage } from './pages/ComponentDemoPage'
import { queryClient } from './lib/queryClient'

function App() {
  return (
    <ErrorBoundary>
      <QueryClientProvider client={queryClient}>
        <Router>
          <Layout>
            <Routes>
              <Route path="/" element={<DashboardPage />} />
              <Route path="/projects" element={<ProjectsPage />} />
              <Route path="/analysis" element={<AnalysisPage />} />
              <Route path="/innovation" element={<InnovationPage />} />
              <Route path="/documents" element={<DocumentsPage />} />
              <Route path="/history" element={<HistoryPage />} />
              <Route path="/settings" element={<SettingsPage />} />
              <Route path="/demo" element={<ComponentDemoPage />} />
              <Route path="/error-demo" element={<ErrorHandlingDemoPage />} />
            </Routes>
          </Layout>
          <ToastContainer />
        </Router>
      </QueryClientProvider>
    </ErrorBoundary>
  )
}

export default App
