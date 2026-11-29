# Hackathon and platform rules on synthetic voices and AI-content disclosure in demo videos (India Runs on Voice, Scaler x Wispr Flow)

Research date: 29 Nov 2026. Method note: from the sandbox only hackos.scaler.com was reachable (via curl through the proxy). WebFetch and curl were refused for YouTube Help, Devpost, Devfolio, ElevenLabs, TechCrunch, wisprflow.ai, MeitY and similar hosts. Everything about those sites below comes from WebSearch result summaries (secondary, paraphrased) and is flagged as such. The official YouTube Help text and the MeitY gazette text were NOT read directly.

Terminology: "official" = text read directly from hackos.scaler.com. "Search-summary" = paraphrase returned by the search tool, not opened by me.

## 1. What the India Runs on Voice (hackos.scaler.com/wispr) pages actually say about the demo video, voice, and AI content

### Takeaway
The only video requirement found is a Round 2 "YouTube demo": public or unlisted YouTube, 3 minutes or less, "showing your product working". No page I could read says the presenter must speak, that the video must show live voice input, or anything about synthetic/TTS narration or AI-content disclosure. The AI tools policy found is permissive (any AI tool allowed). Judging criteria and full rules are not public in what I could read.

### Cited Findings
**Reachability / structure**
- The public routes `/wispr`, `/wispr/rules`, `/wispr/faq`, `/wispr/terms` all return the identical single landing-page HTML (same MD5, 464,260 bytes); there are no separate public rules/FAQ/terms pages. `/terms/` and `/privacy/` (the footer links) return 404. — fetched via curl from [hackos.scaler.com/wispr](https://hackos.scaler.com/wispr)
- A second public page, [hackos.scaler.com/wispr/dashboard.html](https://hackos.scaler.com/wispr/dashboard.html), returns a front-end prototype of the logged-in dashboard (title "Your dashboard · Build for Bharat", `noindex`). It contains a "Preview only / Test controls" panel and states that "Word limits ... are proposed", some policy details "need confirmation" and "Prize details remain unconfirmed". So the Round 2 wording below is real page text but may be a draft/prototype and could differ from what the live logged-in dashboard shows. It also still uses the earlier branding "Build for Bharat" and the Round 2 dates 27-30 Nov (landing page says submit 29 Nov; dashboard text says "by 30 Nov, 11:59 pm" and "Round 2 · 27-30 Nov").

**Landing page (public) - what it says**
- Event: "India Runs on Voice | A Scaler x Wispr Flow hackathon"; 5 Nov to 13 Dec 2026; registrations close 27 Nov; Rs 30 L prize pool across 15 teams; three rounds (Round 1 online warm-up, Round 2 online build, Round 3 finale on campus 13 Dec). Round 2: "One problem statement for everyone... Build your answer by voice, solo or in a team of up to 3." Finale: "Shortlisted teams build and demo in person, in front of Wispr leadership, AI founders and investors." Key dates: 27 Nov problem statement, 29 Nov "Submit your build", 2 Dec shortlist. — [landing page](https://hackos.scaler.com/wispr)
- "tools where voice is the main way in, made for how India lives and works, and built hands-free with Wispr Flow." and "You build them the same way: by talking, not typing." — [landing page](https://hackos.scaler.com/wispr). This is about how teams BUILD (dictating prompts/code via Wispr Flow), not about demo narration.
- FAQ 05 "What do I submit?": "Each round has its own rules. We'll share them with each round when it goes live." FAQ 07 "How are entries judged?": "The evaluation criteria for each round are shared in that round's details when it goes live." — [landing page](https://hackos.scaler.com/wispr)
- FAQ 09 "Can I use any editor or AI tool?": "Yes. Use the editor, terminal and AI tools you like, such as ChatGPT, Claude or Cursor. Flow types wherever your cursor is, so it works with all of them." — [landing page](https://hackos.scaler.com/wispr)
- Searching the landing page text for video, YouTube, synthetic, AI-generated, disclos(ure), rubric, narrat, voiceover returned zero hits (only "demo" in the Round 3 finale blurb).

**Round 2 submission text (from the public dashboard prototype)**
- Required items: "A public GitHub repo, a YouTube demo and a pitch deck PDF. The live link is optional, a small bonus, and never a reason to fail." "You can submit only once, by 30 Nov, 11:59 pm." — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- Video requirement, three phrasings: "2 - Demo video on YouTube: Public or unlisted, 3 minutes or less. Show your product working."; "YouTube demo: A public or unlisted YouTube video. Rules: Shows your working product; 3 minutes or less"; "Public or unlisted, up to 3 minutes, showing your product working." — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- Hosting: "Use a YouTube video link. Videos on Google Drive or other sites are not accepted." FAQ: "Upload it to YouTube as public or unlisted, at most 3 minutes long. Vimeo and Google Drive links are rejected." Submission form checkbox: "My YouTube demo is public or unlisted". Automated check: if "the video is private or too long, the submission goes back to draft" and the submitter is emailed; "Once verified, it can't be changed." — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- Anomaly: the FAQ question "Must the video show a live voice interaction?" is answered only with the upload/length/hosting text above (it does not answer yes or no). Looks like a placeholder/mismatch in the prototype; the question is evidently one organisers anticipated but no actual answer is published.
- "Voice-first" product requirement (about the product, not the video): "The tool must be voice-first, so end users give it input by voice. Submit a working prototype. It doesn't need to be a full product." and "The main task in your product is done by speaking... make it work by voice." Suggested approach: "Design it voice-first: People finish the main flow by speaking"; "Test it: A few real users should finish the task unaided." — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- Code rule: "Write your own code during the hackathon, about 300 lines or more. A starter template with only small changes will not pass." App must start via `docker compose up` without secret keys ("key not set" message acceptable). A "Before you submit" checkbox: "I have read and followed the build instructions." — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- Pitch deck must state "What it depends on: the voice tools, AI models or other services you use, and what happens if they get costly or stop working"; FAQ: third-party dependencies "(voice providers, models, APIs) with their cost or availability risks". So dependency/tool disclosure is expected in the DECK, in the context of cost and availability risk. — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- The prototype also contains a sample free-text field "Used Wispr Flow to dictate prompts, commit notes and this write-up while building." (key `r2Wispr`, in sample data only) and a Round 1 "Wispr Flow verification" (account email match; "It only affects R1 prize eligibility"). Unclear whether Wispr usage is asked for in Round 2. — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- Round 1 text says AI is used in scoring ("a quick quality check reads your ... and gives feedback. AI evaluation then adds to your Round 1 score"). Round 2: "Our team will test each link to decide the results"; Round 1 not scored for Round 2. A "How builds are evaluated" link exists but its content is not in the page source I could read. — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- Round 2 Q&A: "Is there a common problem statement in Round 2? No. Build any idea that fits one of the five themes." (conflicts with the landing page, which says "One problem statement for everyone" on 27 Nov). — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html) vs [landing page](https://hackos.scaler.com/wispr)

### Inferences
- Because the video must "show your product working" and the product must be voice-first, a judge will reasonably expect to see the voice flow function in the video; but the text does not say the human voice must be live or real.
- Nothing published forbids, discourages or penalises TTS narration (or a scripted speech-engine stand-in). Equally, nothing explicitly permits it. It is an unaddressed area, and the "3 minutes or less", public/unlisted YouTube requirements are the only hard video rules.
- The "own code / written by you during the hackathon" rule plus the automated link checks make the product evidence (repo, docker start) the primary gate; the video is a human-judged supporting item.
- A scripted stand-in for the speech engine (e.g. canned transcript instead of real ASR) is not mentioned; the deck rule about listing dependencies suggests honesty about what is real vs mocked would be in line with the organisers' expectations. This is inference only.

### Gaps
- Logged-in "How builds are evaluated" content and any scoring rubric/weights for Round 2: not retrievable (behind login; not in the public prototype source).
- Official Terms & Conditions / rules page: `/terms/` 404s; no public T&C text found. Any clause on AI-generated content, originality or misrepresentation is unverified.
- Whether the live dashboard (as opposed to the prototype) words the video rule differently: unverified.
- Whether "live voice interaction" must appear in the video: the FAQ entry exists but its answer is a mismatch; unverified.

## 2. Wispr Flow's own positioning and guidance

### Takeaway
Wispr Flow is positioned as a dictation/voice-keyboard layer that writes text into any app (and can be used to prompt AI coding tools); it is not a voice-agent or product-voice-interface SDK. I found no Wispr Flow guidance on hackathon demo videos or synthetic voices.

### Cited Findings
- Wispr Flow is AI voice dictation that turns speech into text in whatever app you are using, on Mac, Windows, iPhone (as a keyboard) and Android; removes filler words and self-corrections; Command Mode can launch tools such as Replit and build from a spoken prompt (Zapier's review). — search-summary of [Zapier review](https://zapier.com/blog/wispr-flow/) and [App Store listing](https://apps.apple.com/app/id6497229487)
- The hackathon's own footer describes it as "Voice-to-text AI that turns speech into clear, polished writing in every app." — [landing page](https://hackos.scaler.com/wispr)
- TechCrunch (9 May 2026) covers Wispr Flow's India push (Hinglish/multilingual voice). — search-summary of [TechCrunch](https://techcrunch.com/2026/05/09/voice-ai-in-india-is-hard-wispr-flow-is-betting-on-it-anyway/) (page not opened)
- Related Wispr Flow events found by search: a Wispr x Bolna "Build Out Loud" in-person hackathon (15 Nov 2026) whose rules reportedly require building entirely by voice with Wispr Flow and no typing; and "No Hands: The Wispr Challenge" by WeMakeDevs (16-31 Oct 2026). Neither listing was opened, and no demo-video rule was found for either. — search-summary of [Luma listing](https://luma.com/1a2rjj9r) and [Internshala listing](https://internshala.com/competitions/?p=13297). Note the Scaler dashboard's download link carries `utm_campaign=build-out-loud`, suggesting shared tooling/template with that event.

### Inferences
- The "by voice" expectation in the Scaler event concerns the development workflow (dictating with Flow), and separately a voice-first end-user product. Synthetic narration in the demo video is neither required nor addressed; a voice-first product's own speech input/output is a separate matter from who narrates the video.

### Gaps
- No Wispr Flow blog/doc page about hackathon or demo-video guidance was found or readable.

## 3. Comparable hackathons: norms on demo videos, TTS voiceover, AI-content disclosure

### Takeaway
There is no universal rule. Where rules exist they split: some explicitly accept or even encourage AI/TTS narration when audio is clear (ElevenLabs, Devfolio-style guidance), a few require a real-person pitch, and many AI hackathons allow AI-generated content provided it is disclosed. Typical demo videos are about 2-3 minutes and must show the working product. All of this is from search summaries and should be re-verified at source.

### Cited Findings
- Devfolio judging guide (search-summary): says to "Use voice narration (AI-generated voices are OK if clear)" yet a sibling bullet is reported as "Don't use text-to-speech (AI-generated voice is OK if clear)", i.e. the page appears internally inconsistent; organisers can set their own criteria. — [Devfolio judging guide](https://guide.devfolio.co/docs/guide/participating-in-hackathons/judging-1)
- ElevenLabs hackathon guide (search-summary): video matters a lot ("a brilliant project with a bad video loses to a decent project with a great video"); "spend 80% of your video showing the product in action"; "bad audio kills engagement instantly"; suggests recording in a quiet room "or using ElevenLabs to generate a clean voiceover"; use captions. Terms: judging weights include effective use of partner tech 40% and quality of presentation and demo 20%; judges may decide based only on the text description and video. — [ElevenLabs hackathon guide](https://hacks.elevenlabs.io/guide), [terms](https://hacks.elevenlabs.io/terms)
- Zama Builder Track (search-summary of a community forum thread, not verified at source): a rule quoted as "Real-person pitch only. AI-generated video or voice will not be considered." Direct search for the phrase returned nothing relevant, so this is unconfirmed. — [Zama community thread](https://community.zama.org/t/builder-track-question/4462)
- WeMakeDevs hackathons (AssembleHack25, FutureStack25) require a roughly 2-minute demo video; in the excerpts seen they permit AI tools and do not address synthetic voice. — search-summary of [AssembleHack rules](https://www.wemakedevs.org/hackathons/assemblehack25/rules), [FutureStack rules](https://www.wemakedevs.org/hackathons/futurestack25/rules)
- Google Gemini API Developer Competition (2024, search-summary): demo video required, 30 seconds to 3 minutes; video is the main judged artefact, code verifies it was built; a Google AI forum reply suggested a TTS presentation does not break the rules (community comment, not official). — [official competition page](https://ai.google.dev/competition), [forum thread](https://discuss.ai.google.dev/t/about-the-presentation/34924)
- AI-content disclosure norms (search-summary): PatriotHacks Fall 2025 permits AI-generated content "as long as it is disclosed"; an "A.I. vs H.I." Devpost hackathon allows AI-generated content if clearly attributed; one hackathon asked for a progress timelapse as proof of original, non-AI work. — [PatriotHacks rules](https://patriothacks2025.devpost.com/rules), [A.I. vs H.I. rules](https://csgirlies.devpost.com/rules)
- Devpost-style norms (search-summary): no universal length; ~3 minutes common; video should show the app working on its target device and be on a public platform. — [RevenueCat Shipathon guide](https://www.revenuecat.com/blog/engineering/how-to-win-shipaton-part-4-pitching-your-app), [Devpost example](https://devpost.com/software/xrdc)
- AI Tinkerers video guide (search-summary): production quality does not affect judging score; speak clearly because phone mics may be far away. — [AI Tinkerers guide](https://aitinkerers.org/docs/public/video_production_guide.md?markdown=1)
- No Vapi, Deepgram or AssemblyAI hackathon rules were found, nor OpenAI/Anthropic-specific voice-narration rules.

### Inferences
- Common norm: TTS narration is generally tolerated when the product is the focus and the audio is clear; misrepresentation (faking functionality, passing mocked output as real) is the thing organisers penalise. This is an inference from the above plus general hackathon practice; no source states it as a rule.
- Disclosure norm where AI content is allowed: a short one-line note (in the submission description or the video) such as "narration generated with TTS" is the typical expectation; it costs little.
- Because a minority of events (e.g. Zama, unverified) demand a real person, the absence of a stated rule at Scaler is not a guarantee; asking organisers (Discord, wispr.support@scaler.com, both on the landing page, "We reply within a day") is the clean way to resolve it.

### Gaps
- Primary-source rule text for Devfolio, ElevenLabs, Zama, WeMakeDevs, Devpost events could not be opened. Devfolio's inconsistent wording could not be resolved.
- No comparable voice-agent hackathon (Vapi, Deepgram, AssemblyAI) rules located.

## 4. Platform and legal rules: YouTube synthetic-content disclosure and Indian labelling rules

### Takeaway
YouTube asks creators to disclose realistic altered or synthetic content at upload; a realistic synthetic voice used to impersonate or clone a real person is the clear case. A generic TTS narrator is not squarely listed either way in the sources I could see. India's IT Rules amendment (in force 20 Feb 2026) obliges platforms/intermediaries to label synthetically generated audio/visual content, with carve-outs reported for routine editing and accessibility tools; obligations fall chiefly on intermediaries and tool providers, not on a hackathon entrant narrating a demo.

### Cited Findings
- YouTube: creators must disclose meaningfully altered or synthetic content that looks realistic; no disclosure for clearly unrealistic content (e.g. animation, someone riding a unicorn) or minor edits (colour, lighting, filters, background blur). Examples needing disclosure include "voice cloning someone else's voice to use it for voiceover" and synthetic footage of real places; lists are stated as non-exhaustive. Creators disclose at upload (Details > "Altered content" > Yes); YouTube adds a label in the description (more prominent on the player for sensitive topics) and may add a label itself if content could mislead. Disclosure does not limit reach or monetisation. — search-summary of [YouTube Help: Disclosing use of altered or synthetic content](https://support.google.com/youtube/answer/14328491) and [YouTube blog](https://blog.youtube/news-and-events/disclosing-ai-generated-content). The Help page has since been retitled "Disclosing use of GenAI content", and a related page exists, "Understanding 'How this content was made' disclosures" ([support.google.com/youtube/answer/15447836](https://support.google.com/youtube/answer/15447836)); I could not read either, so wording as of Nov 2026 is unconfirmed.
- The 2024 YouTube announcement is summarised as listing "synthetically generating a person's voice to narrate a video" as requiring disclosure. I did not find a clear statement addressing a non-person, generic text-to-speech voice. — search-summary of [YouTube blog](https://blog.youtube/news-and-events/disclosing-ai-generated-content)
- India: MeitY notified the Information Technology (Intermediary Guidelines and Digital Media Ethics Code) Amendment Rules, 2026 on 10 Feb 2026, in force 20 Feb 2026. They define "synthetically generated information" as audio, visual or audio-visual content artificially or algorithmically created or altered so that it appears real, require prominent labelling and provenance metadata, and add intermediary due-diligence and faster takedown duties. Commentary reports exclusions for routine editing (formatting, compression, colour correction, transcription) that do not materially alter meaning, and for accessibility-type tools (text-to-speech / speech-to-text are named in one source), conditional on not producing false or misleading records. A further April 2026 draft proposed a continuous visible label; I found no confirmation it was finalised. — search-summary of [Khaitan & Co ERGO note](https://khaitanco.com/sites/default/files/2026-02/ERGO%20-%20IT%20Rules%20Amendment%20-%2016%20February%202026.pdf), [Chambers](https://chambers.com/articles/government-notifies-information-technology-amendment-rules-2026), [Business Today](https://www.businesstoday.in/technology/story/govt-tightens-rules-on-ai-generated-content-mandates-labels-and-faster-takedowns-515505-2026-02-10), [Nishith Desai](https://www.nishithdesai.com/research-and-articles/hotline/technology-law-analysis/deepfakes-disclosure-and-due-diligence-unpacking-indias-sgi-amendments-15532)

### Inferences
- A clearly synthetic-sounding TTS narrator describing one's own product, with no real person's voice imitated, is probably outside the YouTube "realistic and could mislead" intent, but a modern near-human TTS voice might be judged "realistic". Ticking the "altered content" disclosure is low-cost and does not affect reach or monetisation per YouTube, so disclosing is the cautious choice. This is my inference, not a YouTube statement.
- The Indian rules are aimed at intermediaries and content that appears real and could deceive; a labelled demo narration is unlikely to be the target, but I have not read the gazette text, so no firm legal conclusion.

### Gaps
- Direct text of the current YouTube Help page and the notified Indian rule (exact exemption wording) not read.
- No check of whether YouTube's policy changed after 2024 beyond the retitling noted.

## 5. Judging norms: does a live, real-speech demo score better; what evidence persuades

### Takeaway
No source gives a direct finding on real versus synthetic speech. General hackathon advice favours showing the product working early and clearly, with clear audio; the Scaler brief itself stresses real users finishing the task unaided.

### Cited Findings
- ElevenLabs guide: show the product early, ~80% of the video on the product in action, clear audio, captions. — search-summary of [ElevenLabs guide](https://hacks.elevenlabs.io/guide)
- AI Tinkerers: production quality does not change judging score; clarity of speech matters. — search-summary of [AI Tinkerers guide](https://aitinkerers.org/docs/public/video_production_guide.md?markdown=1)
- Scaler Round 2 text: "Test it: A few real users should finish the task unaided"; "Shows your working product"; judges "will test each link". — [dashboard.html](https://hackos.scaler.com/wispr/dashboard.html)
- Finale: shortlisted teams "build and demo in person, in front of Wispr leadership, AI founders and investors" (live demo is required later regardless of the video). — [landing page](https://hackos.scaler.com/wispr)

### Inferences
- For a voice-first product, the most persuasive evidence is likely a short, unedited clip of a real person speaking (ideally in a regional language, on a phone) and the product responding live; this directly shows the one thing the theme is about. This is inference from the brief, not a published judging rule.
- If any part of the demo uses scripted/canned speech input or TTS stand-ins, labelling it on screen and in the description and also showing at least one real-speech run would reduce the misrepresentation risk.

### Gaps
- No published judging weights or judge commentary for this hackathon. No evidence found on whether judges score real-speech demos higher.
