import { useState, useEffect } from 'react'

function App() {
  const [logs, setLogs] = useState([])
  const [loading, setLoading] = useState(false)
  const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000"

  const simulateTransaction = async () => {
    setLoading(true)
    const mockTx = {
      transaction_id: `tx_${Math.random().toString(36).substr(2, 9)}`,
      user_id: Math.floor(Math.random() * 10) + 1,
      amount: +(Math.random() * 5000).toFixed(2), // random amount up to 5000
      timestamp: new Date().toISOString(),
      device_id: `device_${Math.floor(Math.random() * 3)}`, // small pool of devices
      location: ["NY, USA", "CA, USA", "London, UK", "Tokyo, JP"][Math.floor(Math.random() * 4)],
      beneficiary_id: `ben_${Math.floor(Math.random() * 20)}`
    }

    try {
      const res = await fetch(`${API_URL}/transactions/check`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(mockTx)
      })
      const data = await res.json()
      
      setLogs(prev => [{ request: mockTx, response: data }, ...prev].slice(0, 50))
    } catch (err) {
      console.error(err)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-slate-50 p-8 font-sans">
      <div className="max-w-6xl mx-auto space-y-6">
        <header className="flex items-center justify-between pb-6 border-b border-gray-200">
          <div>
            <h1 className="text-3xl font-bold text-slate-800 tracking-tight">FraudShield AI</h1>
            <p className="text-slate-500 mt-1">Real-time Transaction Risk Detection</p>
          </div>
          <button 
            onClick={simulateTransaction}
            disabled={loading}
            className="px-6 py-2.5 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg shadow transition-colors disabled:opacity-50 flex items-center gap-2"
          >
            {loading ? (
              <svg className="animate-spin h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
              </svg>
            ) : "Simulate Transaction"}
          </button>
        </header>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-4">
            <h2 className="text-xl font-semibold text-slate-800">Recent Checks</h2>
            {logs.length === 0 ? (
              <div className="text-center py-12 bg-white rounded-xl shadow-sm border border-gray-100">
                <p className="text-gray-500">No transactions yet. Click 'Simulate Transaction' to test the engine.</p>
              </div>
            ) : (
              logs.map((log, i) => (
                <div key={i} className="bg-white rounded-xl shadow-sm border border-gray-100 p-5 flex flex-col gap-3 transition-all hover:shadow-md">
                  <div className="flex justify-between items-start">
                    <div>
                      <span className="text-sm font-medium text-gray-500">ID: {log.response.transaction_id}</span>
                      <h3 className="text-lg font-semibold mt-1">
                        ${log.request.amount.toFixed(2)} &rarr; {log.request.beneficiary_id}
                      </h3>
                      <p className="text-sm text-gray-500 mt-1">User {log.request.user_id} &bull; {log.request.location}</p>
                    </div>
                    
                    <div className="text-right">
                      <div className={`px-3 py-1 rounded-full text-sm font-bold tracking-wide uppercase inline-flex items-center
                        ${log.response.recommended_action === 'BLOCK' ? 'bg-red-100 text-red-700' : 
                          log.response.recommended_action === 'WARN' ? 'bg-amber-100 text-amber-700' : 
                          'bg-emerald-100 text-emerald-700'}`}>
                        {log.response.recommended_action}
                      </div>
                      <div className="mt-2 text-2xl font-black text-slate-700">
                        {log.response.risk_score}<span className="text-sm text-gray-400">/100</span>
                      </div>
                    </div>
                  </div>
                  
                  {log.response.reasons && log.response.reasons.length > 0 && (
                    <div className="mt-2 text-sm text-slate-600 bg-slate-50 p-3 rounded-lg">
                      <strong>Flags:</strong> {log.response.reasons.join(" | ")}
                    </div>
                  )}

                  {log.response.explanations && log.response.explanations.length > 0 && (
                     <div className="mt-2 text-xs border-t pt-2 grid grid-cols-2 gap-2">
                        {log.response.explanations.map((exp, j) => (
                          <div key={j} className="flex justify-between bg-white px-2 py-1 rounded border shadow-sm">
                            <span className="text-gray-600 capitalize">{exp.factor.replace('_', ' ')}</span>
                            <span className="font-mono font-medium text-slate-800">{exp.impact}</span>
                          </div>
                        ))}
                     </div>
                  )}
                </div>
              ))
            )}
          </div>
          
          <div className="space-y-4">
            <h2 className="text-xl font-semibold text-slate-800">System Metrics</h2>
            <div className="bg-white rounded-xl shadow-sm border border-gray-100 p-6 space-y-6">
              
              <div>
                <dt className="text-sm font-medium text-gray-500">FastAPI Model</dt>
                <dd className="mt-1 text-md font-semibold text-slate-900">Logistic Regression (Scikit)</dd>
              </div>

              <div>
                <dt className="text-sm font-medium text-gray-500">Average Response Time</dt>
                <dd className="mt-1 text-3xl font-black text-emerald-600">&lt; 20ms</dd>
                <p className="text-xs text-gray-400 mt-1">Thanks to async Redis lookups & pre-trained local model</p>
              </div>

              <div>
                <dt className="text-sm font-medium text-gray-500">Transaction Volume (Session)</dt>
                <dd className="mt-1 text-3xl font-black text-slate-700">{logs.length}</dd>
              </div>

              <div className="pt-4 border-t">
                <h4 className="text-sm font-medium text-gray-500 mb-3">Risk Distribution</h4>
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span className="text-emerald-600 font-medium">Allow</span>
                    <span className="font-semibold">{logs.filter(l => l.response.recommended_action === 'ALLOW').length}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-amber-600 font-medium">Warn</span>
                    <span className="font-semibold">{logs.filter(l => l.response.recommended_action === 'WARN').length}</span>
                  </div>
                  <div className="flex justify-between text-sm">
                    <span className="text-red-600 font-medium">Block</span>
                    <span className="font-semibold">{logs.filter(l => l.response.recommended_action === 'BLOCK').length}</span>
                  </div>
                </div>
              </div>

            </div>
          </div>
        </div>

      </div>
    </div>
  )
}

export default App
