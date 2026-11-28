"use strict";
/* Browser speech: listening (Web Speech API) and optional read-aloud.

   Facts that shape this file (see research_notes/):
   - Chrome's recognition sends audio to a server, so it needs the network.
   - The engine's `confidence` is not trustworthy; we send ALL alternatives to the
     server, which parses each one and asks if they disagree about a number.
   - getUserMedia needs a secure context (https or localhost). */

const Speech = (() => {
  const Ctor = window.SpeechRecognition || window.webkitSpeechRecognition;
  let rec = null;
  let listening = false;

  const api = {
    supported: !!Ctor,
    secure: window.isSecureContext !== false,
    get listening() { return listening; },

    start({ lang, onInterim, onFinal, onEnd, onError }) {
      if (!Ctor || listening) return false;
      api.cancelSpeech();                       // never listen to our own voice
      rec = new Ctor();
      rec.lang = lang || "hi-IN";
      rec.interimResults = true;
      rec.maxAlternatives = 5;
      rec.continuous = false;

      let finalHeard = false;
      rec.onresult = (e) => {
        const last = e.results[e.results.length - 1];
        const alts = [];
        for (let j = 0; j < last.length; j++) alts.push(last[j].transcript.trim());
        if (last.isFinal) {
          finalHeard = true;
          onFinal && onFinal(alts[0], alts.filter(Boolean));
        } else {
          onInterim && onInterim(alts[0]);
        }
      };
      rec.onerror = (e) => { onError && onError(e.error); };
      rec.onend = () => {
        listening = false;
        onEnd && onEnd(finalHeard);
      };
      try {
        rec.start();
        listening = true;
        return true;
      } catch (_) {
        listening = false;
        return false;
      }
    },

    stop() { if (rec && listening) { try { rec.stop(); } catch (_) { /* ignore */ } } },

    // Read a question aloud. Listening only starts after this has finished.
    say(text, lang) {
      if (!("speechSynthesis" in window) || !text) return;
      api.cancelSpeech();
      const u = new SpeechSynthesisUtterance(text);
      u.lang = lang === "hi" ? "hi-IN" : "en-IN";
      window.speechSynthesis.speak(u);
    },
    cancelSpeech() { if ("speechSynthesis" in window) window.speechSynthesis.cancel(); },
  };
  return api;
})();
