import { useEffect, useState } from "react";
import { classify } from "./api.js";
import UploadCard from "./UploadCard.jsx";
import ResultCard from "./ResultCard.jsx";

export default function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (!file?.type.startsWith("image/")) return setPreview(null);
    const url = URL.createObjectURL(file);
    setPreview(url);
    return () => URL.revokeObjectURL(url);
  }, [file]);

  async function handleFile(next) {
    if (!next || loading) return;
    setFile(next);
    setResult(null);
    setError("");
    setLoading(true);
    try {
      setResult(await classify(next));
    } catch (e) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <>
      <header>
        <div className="brand"><span className="logo">D</span>DocSense</div>
        <a href="/docs" target="_blank" rel="noopener">API Docs</a>
      </header>
      <main>
        <section className="hero">
          <h1>Identify your document in seconds</h1>
          <p>AI-powered classification for Aadhaar Cards, PAN Cards and Marksheets, with a confidence score.</p>
        </section>
        <div className="grid">
          <UploadCard file={file} preview={preview} onFile={handleFile} />
          <ResultCard result={result} error={error} loading={loading} />
        </div>
        <p className="foot">Your file is not saved. It is removed after the prediction.</p>
      </main>
    </>
  );
}
