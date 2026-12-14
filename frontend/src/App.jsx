
import { useState } from "react";
import {
  Cloud, Upload, FileText, LoaderCircle, Sparkles,
  DollarSign, Server, AlertTriangle, CheckCircle2
} from "lucide-react";
import "./App.css";

const API = import.meta.env.VITE_API_URL || "https://cloudwise-ai-80l8.onrender.com";

function App() {
  const [file, setFile] = useState(null);
  const [analysis, setAnalysis] = useState(null);
  const [report, setReport] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleAnalyze() {
    if (!file) {
      setError("Please select an AWS billing CSV file.");
      return;
    }

    setLoading(true);
    setError("");
    setAnalysis(null);
    setReport("");

    try {
      const formData = new FormData();
      formData.append("file", file);

      const analyzeResponse = await fetch(`${API}/analyze`, {
        method: "POST",
        body: formData
      });

      const analyzeResult = await analyzeResponse.json();

      if (!analyzeResponse.ok) {
        throw new Error(analyzeResult.detail || "CSV analysis failed.");
      }

      const data = analyzeResult.data;
      setAnalysis(data);

      const aiResponse = await fetch(`${API}/recommendations`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json"
        },
        body: JSON.stringify({ analysis: data })
      });

      const aiResult = await aiResponse.json();

      if (!aiResponse.ok) {
        throw new Error(aiResult.detail || "AI recommendations failed.");
      }

      setReport(aiResult.recommendations);

    } catch (err) {
      setError(err.message || "Something went wrong.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="app">
      <header className="navbar">
        <div className="brand">
          <div className="brand-icon"><Cloud size={25} /></div>
          <div>
            <h2>CloudWise AI</h2>
            <span>Intelligent Cloud Cost Optimisation</span>
          </div>
        </div>
        <div className="status">
          <span className="status-dot"></span>
          AI Analysis Platform
        </div>
      </header>

      <main className="container">
        <section className="hero">
          <div className="eyebrow">
            <Sparkles size={16} /> AI-POWERED CLOUD INTELLIGENCE
          </div>
          <h1>Take control of your<br />
            <span>cloud spending.</span>
          </h1>
          <p>
            Upload your AWS billing report. Discover spending patterns
            and get actionable optimisation recommendations powered by AI.
          </p>
        </section>

        <section className="upload-card">
          <div className="section-heading">
            <div>
              <h3>Analyse your AWS billing</h3>
              <p>Upload your billing data in CSV format.</p>
            </div>
            <FileText size={27} />
          </div>

          <label className="upload-area">
            <input
              type="file"
              accept=".csv"
              onChange={(e) => {
                setFile(e.target.files[0] || null);
                setError("");
                setAnalysis(null);
                setReport("");
              }}
            />
            <Upload size={32} />
            <strong>{file ? file.name : "Choose your billing CSV"}</strong>
            <span>{file ? "File selected successfully" : "Click here to browse your files"}</span>
          </label>

          <button
            className="analyze-button"
            onClick={handleAnalyze}
            disabled={loading || !file}
          >
            {loading ? (
              <><LoaderCircle className="spin" size={19} /> Analysing billing data...</>
            ) : (
              <><Sparkles size={18} /> Analyse with CloudWise AI</>
            )}
          </button>

          {error && <div className="error"><AlertTriangle size={18} /> {error}</div>}
        </section>

        {analysis && (
          <>
            <section className="results-heading">
              <div>
                <span className="eyebrow">YOUR CLOUD REPORT</span>
                <h2>Billing overview</h2>
              </div>
              <span className="success"><CheckCircle2 size={16} /> CSV processed</span>
            </section>

            <section className="stats">
              <div className="stat-card">
                <DollarSign size={22} />
                <span>Total cloud expenditure</span>
                <strong>${analysis.total_cost.toFixed(2)}</strong>
                <small>USD</small>
              </div>
              <div className="stat-card">
                <Server size={22} />
                <span>Services identified</span>
                <strong>{analysis.service_breakdown.length}</strong>
                <small>AWS services</small>
              </div>
              <div className="stat-card">
                <FileText size={22} />
                <span>Billing records</span>
                <strong>{analysis.total_records}</strong>
                <small>CSV entries</small>
              </div>
            </section>

            <section className="content-card">
              <h3>Service-wise expenditure</h3>
              {analysis.service_breakdown.map((item) => {
                const percentage = analysis.total_cost > 0
                  ? (item.cost / analysis.total_cost) * 100
                  : 0;

                return (
                  <div className="service-row" key={item.service}>
                    <div className="service-info">
                      <strong>{item.service}</strong>
                      <span>${item.cost.toFixed(2)} · {percentage.toFixed(1)}%</span>
                    </div>
                    <div className="progress-track">
                      <div
                        className="progress-fill"
                        style={{ width: `${percentage}%` }}
                      />
                    </div>
                  </div>
                );
              })}
            </section>

            <section className="content-card ai-card">
              <div className="ai-heading">
                <div className="ai-icon"><Sparkles size={22} /></div>
                <div>
                  <h3>Gemini AI recommendations</h3>
                  <p>Cloud optimisation insights based on your billing data</p>
                </div>
              </div>

              {report ? (
                <div className="report">{report}</div>
              ) : (
                <p className="waiting">
                  <LoaderCircle className="spin" size={18} />
                  Waiting for AI recommendations...
                </p>
              )}
            </section>
          </>
        )}

        <footer>
          CloudWise AI · Built for smarter cloud infrastructure spending
          <br />
          <span>Recommendations are indicative and should be validated before implementation.</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
