import { BrowserRouter, Routes, Route } from 'react-router-dom'
import { AppProvider } from './context/AppContext'
import Sidebar from './components/common/Sidebar'
import Dashboard from './pages/Dashboard'
import EnergyMonitoring from './pages/EnergyMonitoring'
import Forecasting from './pages/Forecasting'
import AnomalyDetection from './pages/AnomalyDetection'
import LoadOptimisation from './pages/LoadOptimisation'
import SavingsCO2 from './pages/SavingsCO2'
import DataManagement from './pages/DataManagement'
import Settings from './pages/Settings'

export default function App() {
  return (
    <AppProvider>
      <BrowserRouter>
        <div className="app-shell">
          <Sidebar isLive={true} />
          <main className="main-area">
            <Routes>
              <Route path="/" element={<Dashboard />} />
              <Route path="/monitoring" element={<EnergyMonitoring />} />
              <Route path="/forecasting" element={<Forecasting />} />
              <Route path="/anomalies" element={<AnomalyDetection />} />
              <Route path="/optimisation" element={<LoadOptimisation />} />
              <Route path="/savings" element={<SavingsCO2 />} />
              <Route path="/data" element={<DataManagement />} />
              <Route path="/settings" element={<Settings />} />
            </Routes>
          </main>
        </div>
      </BrowserRouter>
    </AppProvider>
  )
}
