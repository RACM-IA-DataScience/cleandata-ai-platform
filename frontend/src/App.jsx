import { useState, useRef } from 'react'
import axios from 'axios'
import Plot from 'react-plotly.js'
import './App.css'

function App() {
  const [tier, setTier] = useState('free')
  const [file, setFile] = useState(null)
  const [loading, setLoading] = useState(false)
  const [result, setResult] = useState(null)
  const [error, setError] = useState(null)
  const [dragActive, setDragActive] = useState(false)
  const fileInputRef = useRef(null)

  const handleDrag = (e) => {
    e.preventDefault()
    e.stopPropagation()
    if (e.type === "dragenter" || e.type === "dragover") {
      setDragActive(true)
    } else if (e.type === "dragleave") {
      setDragActive(false)
    }
  }

  const handleDrop = (e) => {
    e.preventDefault()
    e.stopPropagation()
    setDragActive(false)
    if (e.dataTransfer.files && e.dataTransfer.files[0]) {
      handleFile(e.dataTransfer.files[0])
    }
  }

  const handleChange = (e) => {
    e.preventDefault()
    if (e.target.files && e.target.files[0]) {
      handleFile(e.target.files[0])
    }
  }

  const handleFile = (selectedFile) => {
    setError(null)
    setResult(null)
    if (selectedFile.type !== "text/csv" && !selectedFile.name.endsWith('.csv')) {
      setError("Please upload a valid CSV file.")
      return
    }
    setFile(selectedFile)
    uploadFile(selectedFile, tier)
  }

  const uploadFile = async (fileToUpload, currentTier) => {
    setLoading(true)
    const formData = new FormData()
    formData.append('file', fileToUpload)
    
    try {
      const response = await axios.post(`http://localhost:8000/api/upload?tier=${currentTier}`, formData, {
        headers: {
          'Content-Type': 'multipart/form-data'
        }
      })
      setResult(response.data)
    } catch (err) {
      setError(err.response?.data?.detail || "An error occurred during upload.")
      setFile(null)
    } finally {
      setLoading(false)
    }
  }

  const switchTier = (newTier) => {
    setTier(newTier)
    setResult(null)
    setFile(null)
    setError(null)
  }

  return (
    <div className="app-container">
      <nav className="navbar">
        <div className="logo premium-gradient-text">CleanData.AI</div>
        <div className={`tier-badge ${tier === 'pro' ? 'tier-pro' : 'tier-free'}`}>
          {tier === 'pro' ? 'Pro Plan Active' : 'Free Tier'}
        </div>
      </nav>

      <main className="main-content">
        <div className="hero-section">
          <h1 className="hero-title">
            Flawless data in <span className="premium-gradient-text">seconds.</span>
          </h1>
          <p className="hero-subtitle">
            Upload your messy CSV files and let our AI automatically clean, standardize, and prepare your data for analysis.
          </p>
        </div>

        <div className="tier-toggle-container glass-panel">
          <button 
            className={`toggle-btn ${tier === 'free' ? 'active' : ''}`}
            onClick={() => switchTier('free')}
          >
            Free Tier (Basic)
          </button>
          <button 
            className={`toggle-btn ${tier === 'pro' ? 'active' : ''}`}
            onClick={() => switchTier('pro')}
          >
            Pro Tier (Advanced)
          </button>
        </div>

        {!loading && !result && (
          <div 
            className={`upload-area glass-panel ${dragActive ? 'drag-active' : ''} ${tier === 'pro' ? 'pro-tier' : ''}`}
            onDragEnter={handleDrag}
            onDragLeave={handleDrag}
            onDragOver={handleDrag}
            onDrop={handleDrop}
            onClick={() => fileInputRef.current.click()}
          >
            <div className="upload-icon">
              <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
                <polyline points="17 8 12 3 7 8"></polyline>
                <line x1="12" y1="3" x2="12" y2="15"></line>
              </svg>
            </div>
            <div className="upload-text">Click or drag & drop your CSV here</div>
            <div className="upload-subtext">
              {tier === 'free' 
                ? 'Free Tier: Max 5MB, up to 10,000 rows. Basic cleaning.' 
                : 'Pro Tier: Up to 250MB, unlimited rows. Outlier detection & Categorical encoding.'}
            </div>
            <input 
              type="file" 
              ref={fileInputRef} 
              className="file-input" 
              accept=".csv"
              onChange={handleChange}
            />
          </div>
        )}

        {loading && (
          <div className="loader"></div>
        )}

        {error && (
          <div className="error-message">
            {error}
          </div>
        )}

        {result && (
          <div className="results-container">
            <h2 style={{marginBottom: '1.5rem'}}>Analysis Results</h2>
            
            <div className="stats-grid">
              <div className="stat-card glass-panel">
                <div className="stat-value">{result.stats.original_rows}</div>
                <div className="stat-label">Original Rows</div>
              </div>
              <div className="stat-card glass-panel">
                <div className="stat-value" style={{color: 'var(--success)'}}>{result.stats.cleaned_rows}</div>
                <div className="stat-label">Cleaned Rows</div>
              </div>
              <div className="stat-card glass-panel">
                <div className="stat-value" style={{fontSize: '1.5rem', display: 'flex', alignItems: 'center', justifyContent: 'center', height: '60px'}}>
                  {result.stats.missing_values_handled ? '✅ Fixed' : 'Perfect'}
                </div>
                <div className="stat-label">Missing Values</div>
              </div>
            </div>

            <div className="glass-panel" style={{padding: '2rem', position: 'relative'}}>
              <div style={{display: 'flex', justifyContent: 'space-between', alignItems: 'center'}}>
                <h3>Data Preview (First 100 rows)</h3>
                {tier === 'pro' ? (
                  <button className="btn btn-pro">Export Full Dataset</button>
                ) : (
                  <button className="btn btn-primary" onClick={() => switchTier('pro')}>Upgrade to Export</button>
                )}
              </div>
              
              <div className="table-wrapper">
                {tier === 'free' && <div className="watermark">FREE TIER PREVIEW</div>}
                <table>
                  <thead>
                    <tr>
                      {result.stats.columns.slice(0, 8).map(col => (
                        <th key={col}>{col}</th>
                      ))}
                      {result.stats.columns.length > 8 && <th>...</th>}
                    </tr>
                  </thead>
                  <tbody>
                    {result.preview.slice(0, 10).map((row, i) => (
                      <tr key={i}>
                        {result.stats.columns.slice(0, 8).map(col => (
                          <td key={`${i}-${col}`}>{String(row[col]).substring(0, 30)}</td>
                        ))}
                        {result.stats.columns.length > 8 && <td>...</td>}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>

            {result.charts && result.charts.length > 0 && (
              <div className="glass-panel" style={{padding: '2rem', marginTop: '2rem', position: 'relative'}}>
                <h3 style={{marginBottom: '1.5rem'}}>Data Visualizations</h3>
                {tier === 'free' && <div className="watermark" style={{fontSize: '3rem'}}>FREE TIER (STATIC)</div>}
                <div style={{display: 'flex', flexWrap: 'wrap', gap: '2rem', justifyContent: 'center'}}>
                  {result.charts.map((chart, index) => (
                    <div key={index} style={{flex: '1 1 45%', minWidth: '300px', backgroundColor: 'var(--bg-dark)', padding: '1rem', borderRadius: '12px', border: '1px solid var(--border-color)', position: 'relative', zIndex: 1}}>
                      {chart.type === 'static' ? (
                        <img src={chart.data} alt={chart.title} style={{width: '100%', height: 'auto', borderRadius: '8px'}} />
                      ) : (
                        <Plot
                          data={chart.data.data}
                          layout={{
                            ...chart.data.layout, 
                            autosize: true,
                            paper_bgcolor: 'transparent',
                            plot_bgcolor: 'transparent',
                            font: { color: 'var(--text-primary)' },
                            margin: { t: 40, r: 10, l: 40, b: 40 }
                          }}
                          useResizeHandler={true}
                          style={{width: '100%', minHeight: '350px'}}
                          config={{displayModeBar: false}}
                        />
                      )}
                    </div>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}
      </main>
    </div>
  )
}

export default App
