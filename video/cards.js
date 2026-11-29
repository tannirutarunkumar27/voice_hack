/* Renders the title and end cards as PNGs for finish_video.py. Text only: no voice, no footage.
   node video/cards.js OUT_DIR "optional note under the title" */
const { chromium } = require("playwright");
const path = require("path");
const OUT = process.argv[2];
const NOTE = process.argv[3] || "";
const fonts = path.resolve(__dirname, "../deck/fonts");
const css = `
@font-face{font-family:I;font-weight:900;src:url(file://${fonts}/Inter-Black.ttf)}
@font-face{font-family:I;font-weight:700;src:url(file://${fonts}/Inter-Bold.ttf)}
body{margin:0;width:1920px;height:1080px;background:#0c1e2c;color:#fff;font-family:I,system-ui,sans-serif;display:flex;flex-direction:column;justify-content:center;padding:0 170px;box-sizing:border-box}
h1{font-size:120px;font-weight:900;margin:0 0 24px;line-height:1.05} h1 b{color:#f2b705}
p{font-size:46px;font-weight:700;margin:0 0 18px;color:#cfe3f3;line-height:1.35} p.small{font-size:36px;color:#9fb8cc}`;
const cards = {
  title: `<h1><b>MaalCheck</b><br>voice receiving check</h1><p>Livelihoods and small business · India Runs on Voice</p>${NOTE ? `<p class="small">${NOTE}</p>` : ""}`,
  end: `<h1><b>MaalCheck</b></h1>
<p>Measured on 74 typed, synthetic lines: 0 saved wrong without a question (95% upper bound 4.9%).</p>
<p>Not tested on real speech with many speakers yet. Savings not measured.</p>
<p class="small">github.com/tannirutarunkumar27/voice_hack</p>`,
};
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 } });
  for (const [k, html] of Object.entries(cards)) {
    await p.setContent(`<style>${css}</style>${html}`);
    await p.waitForTimeout(300);
    await p.screenshot({ path: path.join(OUT, k + ".png") });
  }
  await b.close();
})();
