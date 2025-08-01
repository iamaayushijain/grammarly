// background.js - handles API calls and passes responses back to content scripts

const API_BASE = "http://localhost:8000";

/**
 * Fetch helper for grammar correction.
 * @param {string} text
 * @returns {Promise<string>} corrected text
 */
async function correctGrammar(text) {
  const resp = await fetch(`${API_BASE}/grammar/correct`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ text })
  });
  const data = await resp.json();
  return data.corrected || text;
}

/**
 * Fetch helper for paraphrasing.
 * @param {string} text
 * @returns {Promise<string>} paraphrased text (first sequence)
 */
async function paraphrase(text) {
  const resp = await fetch(`${API_BASE}/paraphrase`, {
    method: "POST",
    headers: {
      "Content-Type": "application/json"
    },
    body: JSON.stringify({ text, num_return_sequences: 1 })
  });
  const data = await resp.json();
  const arr = data.paraphrased;
  return Array.isArray(arr) && arr.length ? arr[0] : text;
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  console.log("Background received message:", msg);
  
  const { action, text } = msg;
  if (!action || !text) {
    console.error("Missing action or text in message");
    sendResponse(text || "");
    return;
  }

  if (action === "grammar") {
    console.log("Processing grammar correction...");
    correctGrammar(text)
      .then(result => {
        console.log("Grammar correction result:", result);
        sendResponse(result);
      })
      .catch(err => {
        console.error("Grammar correction error:", err);
        sendResponse(text); // return original on error
      });
    return true; // signal async
  }
  
  if (action === "paraphrase") {
    console.log("Processing paraphrase...");
    paraphrase(text)
      .then(result => {
        console.log("Paraphrase result:", result);
        sendResponse(result);
      })
      .catch(err => {
        console.error("Paraphrase error:", err);
        sendResponse(text); // return original on error
      });
    return true;
  }
  
  console.error("Unknown action:", action);
  sendResponse(text);
});