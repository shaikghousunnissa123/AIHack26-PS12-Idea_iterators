import { createContext, useContext, useState } from 'react'

const AppContext = createContext(null)

export function AppProvider({ children }) {
  const [backendConnected, setBackendConnected] = useState(false)
  const [activeDataset, setActiveDataset] = useState('Steel_industry_data.csv')

  return (
    <AppContext.Provider
      value={{
        backendConnected,
        setBackendConnected,
        activeDataset,
        setActiveDataset,
      }}
    >
      {children}
    </AppContext.Provider>
  )
}

export function useAppContext() {
  return useContext(AppContext)
}
