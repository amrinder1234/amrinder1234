/**
 * Gemini Plugin — integrates Google's Gemini generative AI API.
 *
 * Requires a GEMINI_API_KEY environment variable. Never commit real keys.
 *
 * Exposes two hooks:
 *   - "gemini:generate"  (runHook)          Fire-and-forget prompt execution.
 *   - "gemini:complete"  (runHookWaterfall) Transform a prompt string into a response.
 *
 * Also attaches a convenience method: manager.gemini.generate(prompt, options).
 */
const https = require("https");

const DEFAULT_MODEL = "gemini-flash-latest";
const DEFAULT_HOST = "generativelanguage.googleapis.com";

function postJson({ host, path, apiKey, body }) {
  return new Promise((resolve, reject) => {
    const payload = JSON.stringify(body);
    const req = https.request(
      {
        host,
        path,
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "Content-Length": Buffer.byteLength(payload),
          "X-goog-api-key": apiKey,
        },
      },
      (res) => {
        let data = "";
        res.on("data", (chunk) => (data += chunk));
        res.on("end", () => {
          if (res.statusCode < 200 || res.statusCode >= 300) {
            return reject(
              new Error(`Gemini API error ${res.statusCode}: ${data}`)
            );
          }
          try {
            resolve(JSON.parse(data));
          } catch (err) {
            reject(new Error(`Failed to parse Gemini response: ${err.message}`));
          }
        });
      }
    );
    req.on("error", reject);
    req.write(payload);
    req.end();
  });
}

function extractText(response) {
  const parts = response?.candidates?.[0]?.content?.parts;
  if (!Array.isArray(parts)) return "";
  return parts.map((p) => p.text || "").join("");
}

async function generate(prompt, options = {}) {
  const apiKey = options.apiKey || process.env.GEMINI_API_KEY;
  if (!apiKey) {
    throw new Error(
      "Gemini plugin: missing API key (set GEMINI_API_KEY env var)"
    );
  }
  const model = options.model || DEFAULT_MODEL;
  const host = options.host || DEFAULT_HOST;
  const path = `/v1beta/models/${encodeURIComponent(model)}:generateContent`;

  const body = {
    contents: [{ parts: [{ text: String(prompt) }] }],
    ...(options.generationConfig
      ? { generationConfig: options.generationConfig }
      : {}),
  };

  const response = await postJson({ host, path, apiKey, body });
  return {
    text: extractText(response),
    raw: response,
  };
}

module.exports = {
  name: "gemini",
  version: "1.0.0",
  description: "Google Gemini generative AI integration",

  register(manager) {
    manager.gemini = { generate };

    manager.addHook("gemini:generate", this.name, async (prompt, options) => {
      const { text } = await generate(prompt, options);
      return text;
    });

    manager.addHook("gemini:complete", this.name, async (prompt, options) => {
      const { text } = await generate(prompt, options);
      return text;
    });
  },

  destroy() {},

  _internal: { generate, extractText },
};
