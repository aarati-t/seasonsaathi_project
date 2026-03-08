import React, { useMemo, useState } from 'react';
import { postAnalysis } from './api';

const demoParams = [
  { icon: '🧪', label: 'pH 6.2 — Slightly acidic' },
  { icon: '🌱', label: 'Nitrogen: Low' },
  { icon: '💧', label: 'Moisture stress: Moderate' },
  { icon: '🪨', label: 'Soil texture: Clay loam' }
];

const questionSuggestions = [
  'Should I apply lime?',
  'Should I use rotavator this season?',
  'Should I wait for more rain before sowing?',
  'Should I reduce urea this time?'
];

const steps = [
  'Upload soil report',
  'Enter farm context',
  'Ask question',
  'AI analysis',
  'Output'
];

function ConfidenceBadge({ confidence }) {
  const map = {
    HIGH: { emoji: '🟢', text: 'High', desc: 'Many similar farms benefited', cls: 'high' },
    MEDIUM: { emoji: '🟡', text: 'Medium', desc: 'Mixed results', cls: 'medium' },
    LOW: { emoji: '🔴', text: 'Low', desc: 'High uncertainty', cls: 'low' }
  };
const key = (confidence || 'MEDIUM').toUpperCase();
const item = map[key] || map.MEDIUM;
  return (
    <div className={`confidence-card ${item.cls}`}>
      <div className="confidence-emoji">{item.emoji}</div>
      <div className="confidence-title">{item.text} Confidence</div>
      <div className="confidence-desc">{item.desc}</div>
    </div>
  );
}

export default function App() {
  const [soilFile, setSoilFile] = useState(null);
  const [soilParams, setSoilParams] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);
  const [form, setForm] = useState({
    farmer_id: 'demo-farmer-001',
    crop: 'soybean',
    irrigation: 'rain-fed',
    machinery: 'manual-cultivator',
    water_source: 'rain-fed',
    village: 'Dahanu Cluster',
    farm_size_acres: 2,
    observations: 'Last season waterlogging on one side of field',
    question: 'Should I apply lime?',
    language: 'en'
  });

  const activeStep = useMemo(() => {
    if (result) return 4;
    if (loading) return 3;
    if (form.question) return 2;
    if (form.crop) return 1;
    return 0;
  }, [form, loading, result]);

  const onFileChange = (event) => {
    const file = event.target.files?.[0];
    setSoilFile(file || null);
    if (file) {
      setSoilParams(demoParams);
    }
  };

  const setField = (name, value) => {
    setForm((prev) => ({ ...prev, [name]: value }));
  };

  const runDemo = () => {
    setSoilFile({ name: 'soil_report_sample.jpg' });
    setSoilParams(demoParams);
    setForm({
      farmer_id: 'demo-farmer-001',
      crop: 'soybean',
      irrigation: 'rain-fed',
      machinery: 'manual-cultivator',
      water_source: 'rain-fed',
      village: 'Dahanu Cluster',
      farm_size_acres: 2,
      observations: 'Last season waterlogging on one side of field',
      question: 'Should I apply lime?',
      language: 'en'
    });
    setResult(null);
    setError('');
  };

  const submit = async () => {
    setLoading(true);
    setError('');
    setResult(null);
    try {
      const payload = {
        ...form,
        soil_report_uploaded: !!soilFile,
        extracted_params: soilParams
      };
      const response = await postAnalysis(payload,soilFile);
      setResult(response);
    } catch (err) {
      setError(err.message || 'Something went wrong.');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="app-shell">
      <header className="header">
        <div>
          <div className="brand">🌱 SeasonSaathi</div>
          <div className="subbrand">AI Risk Companion · Explainable, not prescriptive</div>
        </div>
        <button className="secondary-btn" onClick={runDemo}>Load Demo</button>
      </header>

      <div className="stepbar">
        {steps.map((step, index) => (
          <div key={step} className={`step-item ${index <= activeStep ? 'active' : ''}`}>
            <span className="step-index">{index + 1}</span>
            <span>{step}</span>
          </div>
        ))}
      </div>

      <div className="card">
        <h2>1. Upload soil report photo <span className="optional">Optional</span></h2>
        <p className="muted">Farmers in your current dataset may not have soil testing. The system still works without this input.</p>
        <label className="upload-box">
          <input type="file" accept="image/*,.pdf" onChange={onFileChange} />
          <span>{soilFile ? `Uploaded: ${soilFile.name}` : 'Click to upload photo / PDF'}</span>
        </label>
        {soilParams.length > 0 && (
          <div className="chip-row">
            {soilParams.map((item) => <span className="chip" key={item.label}>{item.icon} {item.label}</span>)}
          </div>
        )}
      </div>

      <div className="card">
        <h2>2. Enter farm context</h2>
        <div className="grid">
          <div>
            <label>Crop</label>
            <select value={form.crop} onChange={(e) => setField('crop', e.target.value)}>
              <option value="soybean">Soybean</option>
              <option value="cotton">Cotton</option>
              <option value="rice">Rice</option>
              <option value="wheat">Wheat</option>
            </select>
          </div>
          <div>
            <label>Irrigation</label>
            <select value={form.irrigation} onChange={(e) => setField('irrigation', e.target.value)}>
              <option value="rain-fed">Rain-fed</option>
              <option value="borewell">Borewell</option>
              <option value="canal">Canal</option>
              <option value="drip">Drip</option>
            </select>
          </div>
          <div>
            <label>Machinery</label>
            <select value={form.machinery} onChange={(e) => setField('machinery', e.target.value)}>
              <option value="manual-cultivator">Manual cultivator</option>
              <option value="tractor">Tractor</option>
              <option value="rotavator">Rotavator</option>
              <option value="none">No machinery</option>
            </select>
          </div>
          <div>
            <label>Farm size (acres)</label>
            <input type="number" value={form.farm_size_acres} onChange={(e) => setField('farm_size_acres', Number(e.target.value))} />
          </div>
          <div>
            <label>Village / Cluster</label>
            <input value={form.village} onChange={(e) => setField('village', e.target.value)} />
          </div>
          <div>
            <label>Language</label>
            <select value={form.language} onChange={(e) => setField('language', e.target.value)}>
              <option value="en">English</option>
              <option value="hi">Hindi</option>
            </select>
          </div>
          <div className="full-span">
            <label>Observation / season context</label>
            <textarea rows="3" value={form.observations} onChange={(e) => setField('observations', e.target.value)} />
          </div>
        </div>
      </div>

      <div className="card">
        <h2>3. Ask question</h2>
        <div className="chip-row">
          {questionSuggestions.map((q) => (
            <button key={q} className="chip-button" onClick={() => setField('question', q)}>{q}</button>
          ))}
        </div>
        <textarea rows="3" value={form.question} onChange={(e) => setField('question', e.target.value)} />
        <button className="primary-btn" onClick={submit} disabled={loading || !form.question.trim()}>
          {loading ? 'Analyzing...' : '4. Run AI analysis'}
        </button>
        {error && <div className="error-box">{error}</div>}
      </div>

      {loading && (
        <div className="card">
          <h2>4. AI analysis</h2>
          <p className="muted">Comparing similar farms, checking weather/rain context, scoring decision confidence, generating explanation.</p>
          <div className="loader"></div>
        </div>
      )}

      {result && (
        <div className="card result-card">
          <h2>5. Output</h2>
          <ConfidenceBadge confidence={result?.confidence || 'MEDIUM'} />
          <div className="result-grid">
            <div>
              <h3>Signal</h3>
              <p>{result.signal}</p>
            </div>
            <div>
              <h3>Risk score</h3>
              <p>{result.risk_score} / 100</p>
            </div>
            <div>
              <h3>Path used</h3>
              <p>{result.explanation_source}</p>
            </div>
            <div>
              <h3>Machine safety</h3>
              <p>{result.machine_advice}</p>
            </div>
            <div>
              <h3>Soil source</h3>
              <p>{result.soil_source}</p>
            </div>
            <div>
              <h3>Resolved soil</h3>
              <p>{result.resolved_soil}</p>
            </div>
          </div>

          <h3>Explanation</h3>
          <p className="explanation">{result.plain_reason}</p>
          {result.plain_reason_hi && (
            <>
              <h3>Hindi</h3>
              <p className="explanation">{result.plain_reason_hi}</p>
            </>
          )}

          <h3>Cause → effect</h3>
          <ul>
           {result.cause_chain.map((item, idx) => (
                <div key={idx} style={{
                  display: 'flex', alignItems: 'flex-start', gap: '12px',
                  marginBottom: '10px', padding: '12px 16px',
                  background: 'rgba(255,255,255,0.04)',
                  borderLeft: '3px solid #C1714A', borderRadius: '6px'
                }}>
                  <span style={{ fontWeight: 700, color: '#E8A838', minWidth: '20px' }}>
                    {idx + 1}
                  </span>
                  <div>
                    <div style={{ fontWeight: 600, color: '#F5EDD8' }}>{item.factor}</div>
                    <div style={{ color: '#9A8060', fontSize: '0.85rem', marginTop: '3px' }}>
                      → {item.effect}
                    </div>
                  </div>
                </div>
              ))}
          </ul>

          <h3>Peer farms</h3>
          <div className="peer-grid">
           {(result.peers || []).map((peer, idx) => (
              <div className="peer-card" key={idx}>
                <div className="peer-name">{peer.name}</div>
                <div>{peer.action}</div>
                <div className={`peer-outcome ${peer.type}`}>{peer.outcome}</div>
              </div>
            ))}
          </div>

          <h3>Safe options</h3>
          <ol>
           {(result.safe_options || []).map((opt, idx) => <li key={idx}>{opt}</li>)}
          </ol>
        </div>
      )}
    </div>
  );
}
