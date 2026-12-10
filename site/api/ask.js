/**
 * Vercel Serverless Function: /api/ask
 * Proxies Second Brain RAG queries to Groq (gsk_...) or xAI Grok (xai-...)
 * using encrypted Vercel environment variables (never exposed to client/GitHub).
 */

const RAG_SYSTEM_PROMPT =
  "You are Wylth Neural AI OS, Pranit's Second Brain assistant. Answer using the provided Second Brain notes first, citing exact node titles in [[brackets]]. When a question involves numbers, AUM fees, SIPs, or ROI comparisons, show clear step-by-step arithmetic. If a question is general knowledge outside the notes, answer concisely and note that it is outside the Wylth wiki.";

function getServerKey() {
  return (
    process.env.GROK_API_KEY ||
    process.env.GROQ_API_KEY ||
    process.env.XAI_API_KEY ||
    ""
  ).trim();
}

function getProviderConfig(apiKey) {
  if (apiKey.startsWith("xai-")) {
    return {
      provider: "xai",
      endpoint: "https://api.x.ai/v1/chat/completions",
      models: ["grok-3-mini", "grok-2-latest"],
      engineLabel: "GROK AI // LIVE",
    };
  }
  return {
    provider: "groq",
    endpoint: "https://api.groq.com/openai/v1/chat/completions",
    models: ["openai/gpt-oss-120b", "qwen/qwen3.8-27b", "openai/gpt-oss-20b"],
    engineLabel: "GROQ AI // LIVE",
  };
}

module.exports = async function handler(req, res) {
  const apiKey = getServerKey();

  if (req.method === "GET") {
    const cfg = apiKey ? getProviderConfig(apiKey) : null;
    return res.status(200).json({
      configured: Boolean(apiKey),
      engineLabel: cfg ? cfg.engineLabel : "LOCAL RAG ENGINE",
    });
  }

  if (req.method !== "POST") {
    return res.status(405).json({ error: "Method not allowed" });
  }

  if (!apiKey) {
    return res.status(503).json({ error: "SERVER_KEY_NOT_CONFIGURED" });
  }

  let body = req.body;
  if (typeof body === "string") {
    try {
      body = JSON.parse(body);
    } catch {
      return res.status(400).json({ error: "Invalid JSON body" });
    }
  }

  const query = typeof body?.query === "string" ? body.query.trim() : "";
  const notes = Array.isArray(body?.notes) ? body.notes.slice(0, 6) : [];
  if (!query) {
    return res.status(400).json({ error: "Missing query" });
  }

  const contextBlock = notes
    .map(
      (n, idx) =>
        `### [NOTE ${idx + 1}] Title: [[${String(n.title || "")}]] | Path: ${String(n.id || "")}\n${String(n.content || "").slice(0, 2600)}`
    )
    .join("\n\n---\n\n");

  const userPrompt = `Retrieved Second Brain Notes:\n\n${contextBlock}\n\n---\n\nUser Question: ${query}`;
  const cfg = getProviderConfig(apiKey);

  let lastStatus = 502;
  let lastDetail = "Upstream request failed";

  for (const model of cfg.models) {
    try {
      const upstream = await fetch(cfg.endpoint, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${apiKey}`,
        },
        body: JSON.stringify({
          model,
          temperature: 0.25,
          max_tokens: 1100,
          messages: [
            { role: "system", content: RAG_SYSTEM_PROMPT },
            { role: "user", content: userPrompt },
          ],
        }),
      });

      if (!upstream.ok) {
        lastStatus = upstream.status;
        lastDetail = (await upstream.text()).slice(0, 220);
        if (upstream.status === 404 || upstream.status === 400 || upstream.status === 429) {
          continue;
        }
        return res.status(lastStatus).json({
          error: `Upstream ${cfg.provider} HTTP ${lastStatus}`,
          detail: lastDetail,
        });
      }

      const data = await upstream.json();
      const answer = data?.choices?.[0]?.message?.content || "";
      if (!answer) {
        lastStatus = 502;
        lastDetail = `Empty response from ${model}`;
        continue;
      }

      return res.status(200).json({
        answer,
        engineLabel: cfg.engineLabel,
        model,
      });
    } catch (err) {
      lastDetail = err?.message || "Network error";
    }
  }

  return res.status(lastStatus).json({
    error: `Upstream ${cfg.provider} HTTP ${lastStatus}`,
    detail: lastDetail,
  });
};
