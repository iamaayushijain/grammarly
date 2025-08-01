// Simplified Content Script
// Always keep one popup visible. Shows selected text, lets user fix grammar or paraphrase.
// The popup never gets removed; it simply updates its content.
// Loader + result messages are displayed inside the same popup.

(() => {
  // API calls are handled by the extension's service-worker (background.js)
  const API_BASE = "http://localhost:8000"; // kept for background.js

  // Create popup once --------------------------------------------
  const popup = document.createElement("div");
  popup.id = "gph-popup";
  popup.style.cssText = `
    position: absolute;
    top: 0;
    left: 0;
    z-index: 2147483647;
    background: #ffffff;
    border: 1px solid #ddd;
    border-radius: 8px;
    box-shadow: 0 4px 12px rgba(0,0,0,0.15);
    padding: 12px 16px;
    font-family: -apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;
    min-width: 260px;
    max-width: 320px;
    user-select: none;
    display: none; /* hidden until text selected */
  `;
  popup.innerHTML = `
    <div id="gph-selected" style="font-size:13px;color:#555;margin-bottom:8px;">Select text to begin</div>
    <div style="display:flex;gap:8px;margin-bottom:8px;">
      <button id="gph-grammar" style="flex:1;padding:6px 8px;background:#4285f4;border:none;border-radius:4px;color:#fff;cursor:pointer;font-size:14px;">✓ Fix Grammar</button>
      <button id="gph-paraphrase" style="flex:1;padding:6px 8px;background:#34a853;border:none;border-radius:4px;color:#fff;cursor:pointer;font-size:14px;">🔄 Paraphrase</button>
    </div>
    <div id="gph-result" style="font-size:14px;line-height:1.4;color:#2e7d32;"></div>
  `;
  document.body.appendChild(popup);

  // References ---------------------------------------------------
  const selectedEl = popup.querySelector("#gph-selected");
  const resultEl   = popup.querySelector("#gph-result");
  const grammarBtn = popup.querySelector("#gph-grammar");
  const parapBtn   = popup.querySelector("#gph-paraphrase");

  let currentText = "";

  // Helper : show loader
  function showLoader(btn){
    btn.disabled = true;
    const original = btn.textContent;
    btn.dataset.original = original;
    btn.textContent = "⏳";
  }
  // Helper : reset loader
  function resetLoader(btn){
    btn.disabled = false;
    if(btn.dataset.original){
      btn.textContent = btn.dataset.original;
      delete btn.dataset.original;
    }
  }

  // Process text -------------------------------------------------
  function process(action){
    if(!currentText){
      resultEl.style.color = "#c62828";
      resultEl.textContent = "Please select some text first.";
      return;
    }
    resultEl.style.color = "#555";
    resultEl.textContent = "Processing…";

    const btn = action==="grammar"?grammarBtn:parapBtn;
    showLoader(btn);

    chrome.runtime.sendMessage({action,text:currentText}, (out)=>{
      resetLoader(btn);
      if(chrome.runtime.lastError){
        console.error(chrome.runtime.lastError);
        resultEl.style.color="#c62828";
        resultEl.textContent="Error: "+chrome.runtime.lastError.message;
        return;
      }
      resultEl.style.color = "#2e7d32";
      if(!out) {
        resultEl.textContent="(no change or error)";
      }else{
        resultEl.textContent = out;
      }
    });
  }

  // Prevent selection from collapsing when clicking inside popup
  popup.addEventListener("mousedown", (e)=>{
    e.preventDefault();
  });

  grammarBtn.addEventListener("click", ()=>process("grammar"));
  parapBtn.addEventListener("click", ()=>process("paraphrase"));

  // Update selected text & popup position -----------------------
  document.addEventListener("selectionchange", ()=>{
    const sel = window.getSelection();
    const text = sel && !sel.isCollapsed ? sel.toString().trim() : "";
    if(text){
      currentText = text;
      selectedEl.textContent = `Selected: "${text.length>50?text.slice(0,47)+"…":text}"`;
      resultEl.textContent = "";
      // position popup near selection
      const rect = sel.getRangeAt(0).getBoundingClientRect();
      popup.style.top = `${rect.bottom + window.scrollY + 8}px`;
      popup.style.left = `${rect.left + window.scrollX}px`;
      popup.style.display = "block";
    }else{
      // If focus/click is inside the popup itself, keep it visible
      if(popup.contains(document.activeElement)) return;
      popup.style.display = "none";
      currentText="";
    }
  });
})();