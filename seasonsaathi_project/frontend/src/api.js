const API_TIMEOUT_MS = 300000; // 5 minutes

export async function postAnalysis(payload, file) {

  //const baseUrl = import.meta.env.VITE_API_URL || "http://localhost:8000";
  const baseUrl = "https://wcfqnnps4ck7dig2y3uesktoh40tkdre.lambda-url.eu-north-1.on.aws";
  const formData = new FormData();

  Object.keys(payload).forEach((key) => {
    formData.append(key, payload[key]);
  });

  if (file) {
    formData.append("soil_report", file);
  }

  const controller = new AbortController();

  const timeout = setTimeout(() => {
    controller.abort();
  }, API_TIMEOUT_MS);

  try {

    const response = await fetch(`${baseUrl}/api/v1/analyze`, {
      method: "POST",
      body: formData,
      signal: controller.signal
    });

    clearTimeout(timeout);

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    return await response.json();

  } catch (err) {

    console.warn("Backend slow or unreachable → switching to demo");

    return {
      confidence: "MEDIUM",
      signal: "WAIT",
      risk_score: 52,
      plain_reason: "Demo mode: backend unavailable.",
      plain_reason_hi: "",
      cause_chain: [],
      peers: [],
      safe_options: [],
      explanation_source: "demo_ui",
      machine_advice: "Use demo data"
    };

  }

}