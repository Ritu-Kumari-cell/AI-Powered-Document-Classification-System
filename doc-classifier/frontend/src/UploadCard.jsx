import { useState } from "react";

export default function UploadCard({ file, preview, onFile }) {
  const [over, setOver] = useState(false);

  function drop(e) {
    e.preventDefault();
    setOver(false);
    onFile(e.dataTransfer.files[0]);
  }

  return (
    <section className="card">
      <h2>Upload</h2>
      <label
        id="drop"
        className={over ? "over" : ""}
        tabIndex={0}
        onKeyDown={(e) => {
          if (e.key === "Enter" || e.key === " ") {
            e.preventDefault();
            e.currentTarget.querySelector("input").click();
          }
        }}
        onDragOver={(e) => { e.preventDefault(); setOver(true); }}
        onDragLeave={() => setOver(false)}
        onDrop={drop}
      >
        <input
          id="file"
          type="file"
          accept=".jpg,.jpeg,.png,.pdf"
          hidden
          onChange={(e) => { onFile(e.target.files[0]); e.target.value = ""; }}
        />
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M12 16V4m0 0L7 9m5-5l5 5M4 16v3a1 1 0 001 1h14a1 1 0 001-1v-3" />
        </svg>
        <strong>Drag and drop your file</strong>
        <span>or click to browse</span>
        <small>JPG, PNG or PDF, up to 5 MB</small>
      </label>
      {file && (
        <figure>
          {preview && <img id="preview" src={preview} alt="Selected document preview" />}
          <figcaption>{file.name}</figcaption>
        </figure>
      )}
    </section>
  );
}
