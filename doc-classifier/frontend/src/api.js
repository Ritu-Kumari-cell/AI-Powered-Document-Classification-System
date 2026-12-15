async function call(url, options) {
  const res = await fetch(url, options);
  const body = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(typeof body.detail === "string" ? body.detail : "Request failed");
  return body;
}

export async function classify(file) {
  const form = new FormData();
  form.append("file", file);
  const { file_id } = await call("/upload", { method: "POST", body: form });
  return call("/predict", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ file_id }),
  });
}
