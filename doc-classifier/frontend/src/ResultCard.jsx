const NAMES = { aadhaar: "Aadhaar Card", pan: "PAN Card", marksheet: "Marksheet", other: "Other / Unknown" };
const pct = (v) => (v * 100).toFixed(1) + "%";

export default function ResultCard({ result, error, loading }) {
  return (
    <section className="card" aria-live="polite">
      <h2>Result</h2>
      {loading && <div id="loading"><span className="spinner" />Analyzing document…</div>}
      {error && <p id="error" role="alert">{error}</p>}
      {!loading && !error && !result && <p className="muted">Upload a document to see the prediction here.</p>}
      {result && <Prediction {...result} />}
    </section>
  );
}

function Prediction({ document_type, confidence, needs_review, scores }) {
  const ring = { "--value": confidence * 100, "--color": needs_review ? "var(--warn)" : "var(--ok)" };
  return (
    <div id="result">
      <div className="summary">
        <div id="ring" style={ring}><span id="percent">{pct(confidence)}</span></div>
        <div>
          <h3>{NAMES[document_type] ?? document_type}</h3>
          <span id="badge" className={needs_review ? "warn" : ""}>
            {needs_review ? "Needs manual review" : "High confidence"}
          </span>
        </div>
      </div>
      {Object.entries(scores).sort((a, b) => b[1] - a[1]).map(([key, value]) => (
        <div className="row" key={key}>
          <div className="meta"><span>{NAMES[key] ?? key}</span><span>{pct(value)}</span></div>
          <div className="track"><div className="fill" style={{ width: pct(value) }} /></div>
        </div>
      ))}
    </div>
  );
}
