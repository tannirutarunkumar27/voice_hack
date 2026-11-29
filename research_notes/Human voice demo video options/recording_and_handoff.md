# Recording a voiced screen demo (Android / laptop) and handing it to an assistant with ffmpeg

Research date 29 Nov 2026. Search tool snippets were used heavily. Several official sites (support.apple.com, faq.whatsapp.com, docs.github.com) could not be fetched directly (DNS blocked in this container), so those facts come from search-result snippets of the official pages and are flagged where that matters. Items from my own knowledge or my own tests are labelled "Inference" or "Tested", never "Cited".

## 1. Android: built-in screen recorders, mic vs internal audio, and conflict with Chrome speech recognition

### Takeaway
Samsung and Xiaomi/Redmi recorders let you choose mic, media/system sound, or both, but Android's own audio-sharing rules say two ordinary apps can never receive the mic at the same time. So a screen recorder capturing the mic while Chrome's speech recognition listens is very likely to fail, silencing one of them. This could not be confirmed with a source specific to Chrome plus a screen recorder, so it must be tested in 1 minute on the real phone before relying on it. The safe workaround is to record narration separately, or record the screen silently and lay the voice over.

### Cited Findings
- Android 10+ priority rules: "Two ordinary apps can never capture audio at the same time." When two ordinary apps capture, only one gets audio and the other gets silence. If neither is privacy-sensitive, the app with a UI on top receives audio; if neither has a UI, the one that started most recently wins. Before Android 10 it was first-come-first-served and the second app errored. — [Android Developers: Sharing audio input](https://developer.android.com/media/platform/sharing-audio-input)
- "Privileged" apps (pre-installed, e.g. Google Assistant, accessibility services) get higher priority and in some cases can share input with an ordinary app (only if the Assistant is in the background and the other app is not privacy-sensitive; an accessibility service shares if its UI is on top). A pre-installed OEM screen recorder is not named as privileged in this doc. — [Android Developers: Sharing audio input](https://developer.android.com/media/platform/sharing-audio-input)
- Android 9+: an app without foreground UI/service that starts capturing gets silence, even if it is the only one capturing. A screen recorder runs as a foreground service, so this matters less. — [Android Developers: Sharing audio input](https://developer.android.com/media/platform/sharing-audio-input)
- Samsung (One UI) screen recorder offers sound options: No sound, Media sounds, or Media sounds and mic; set from the Quick panel before recording or in the recorder's settings (Settings > Advanced features > Screenshots and screen recordings). Availability varies by model and software version. — [Samsung US support](https://www.samsung.com/us/support/answer/ANS00084187), [Samsung UK support](https://www.samsung.com/uk/support/mobile-devices/record-and-capture-your-galaxy-phone-screen/)
- Samsung states phone, VoIP and video calls cannot be recorded with the screen recorder, and some apps may block recording for copyright reasons. A Samsung Community thread reports Media sound capturing nothing from Google Maps/Waze on an S23 (suspected text-to-speech audio is not capturable). A user report, not an official fix. — [Samsung AE support](https://www.samsung.com/ae/support/mobile-devices/how-to-use-the-screen-recording-feature-on-your-samsung-galaxy-smartphone/), [Samsung Community](https://eu.community.samsung.com/t5/mobile-apps-services/s23-screen-recorder-not-capturing-app-sound-only/td-p/11066162)
- Xiaomi/Redmi (MIUI/HyperOS): third-party guides say the recorder has a "Sound source" setting (gear icon on the recorder panel) with options including mute, system sound, microphone, and on some versions both. These are third-party guides, not Xiaomi documentation, and labels vary by model. — [Technobezz, Redmi Note 14 Pro](https://www.technobezz.com/how-to-screen-record-redmi-note-14-pro), [DevicesFAQ, Redmi K80](https://www.devicesfaq.com/en/record-screen/xiaomi-redmi-k80), [Dr.Fone HyperOS](https://drfone.wondershare.com/android-xiaomi/record-screen-internal-audio-xiaomi-hyperos.html)
- Stack Overflow report (mirrored): on Android Chrome, running webkitSpeechRecognition while separately recording audio gave working recognition but a silent recording, consistent with an either/or mic. Old (2014-era) report. — [Stack Overflow mirror](https://kaweah.freedombox.rocks/kiwix/content/stackoverflow.com_en_all_2023-11/questions/25920854/failure-to-record-audio-while-using-webkitspeechrecognition-on-android-chrome)
- Apps can opt out of internal-audio capture (playback capture) via their manifest, and internal audio generally needs Android 10+; third-party recorders (AZ, Medal) are the usual alternative where the built-in one lacks it. Source is a vendor blog (StreamYard) so treat as secondary. — [StreamYard](https://streamyard.com/blog/record-android-screen-with-system-sound)
- Browser/recording-side workarounds for mic plus tab audio on desktop are a common pattern: capture mic separately and mix. — [Chromium extensions group thread](https://groups.google.com/a/chromium.org/g/chromium-extensions/c/ss_ZjzZAuAs)

### Inferences
- Likely behaviour: when Chrome starts speech recognition (Chrome UI on top) while the screen recorder holds the mic, Android's rule gives the mic to one and silence to the other. Most likely outcome is that recognition works (Chrome in foreground) and the recording has a silent or dead mic track after that point, or the recognition errors out. Which one loses depends on who started capturing first and on the phone's OS version/OEM tweaks. Not documented for these specific apps.
- Worth noting: the app's speech recognition on Android Chrome is performed by Google's speech service, which may itself count as a privileged/assistant-type capture; unverified. Real behaviour on the owner's Redmi/Samsung is the only reliable answer.
- Internal (media) audio capture is NOT needed for the mic-based demo, unless the app plays sounds the owner wants on the video. Recording "Media sounds" avoids the mic conflict only for the app's own audio output, not the owner's voice.
- Fast test (2 min): start the recorder with Mic on, open the web app, use the speech feature, say a sentence, stop, play back. If the voice is audible in the recording AND the app recognised the speech, done. If not, use workaround A or B below.
- Workaround A (recommended, no second device): record the screen with sound muted while using the app with real speech recognition working, narrate the same flow afterwards (or beforehand) with the voice memo app as a separate audio file, and let the assistant sync them (see section 5). The demo then shows the app responding, with a voice-over rather than the live voice.
- Workaround B: second phone or laptop voice recorder running next to the first phone, recording the owner's speech live (the speaker/mic of the demo phone still works for Chrome). A clap or spoken "3, 2, 1" at the start gives the assistant a sync marker. Needs two devices.
- Workaround C: use a laptop (section 2) where the OS shares the mic more flexibly, though even there this is unconfirmed.
- Using a Bluetooth/wired headset mic for the recorder while Chrome uses the phone mic is not a documented fix; Android's per-app silencing is policy-based, not per-device. Unverified.

### Gaps
- No official Google, Samsung or Xiaomi source says what happens when the built-in screen recorder's mic and Chrome Web Speech recognition are used together. Not found.
- No official Xiaomi/Redmi documentation for sound-source options; only third-party guides. Whether "system sound + microphone" exists on the owner's specific Redmi model/HyperOS version is unverified.
- Whether OEM screen recorders count as "privileged" under Android's audio rules (which could allow both to receive audio) is not stated in Android docs.
- Google Pixel built-in recorder mic options not researched (the owner uses Redmi/Samsung/Realme). Realme (ColorOS/realme UI) recorder options not researched.

## 2. Laptop (Windows / macOS): simplest recorder, mic + system audio, and mic sharing with Chrome speech recognition

### Takeaway
On Windows, Xbox Game Bar (Win+Alt+R, Win+Alt+M for mic) is built in and can record mic and computer sound, but only for app windows, not the desktop or File Explorer, and has reports of missing mic audio when another app uses the mic. Clipchamp (browser tab audio) and OBS are alternatives. Desktop mic sharing between recorder and Chrome speech recognition is plausible but not confirmed by any source found; test first.

### Cited Findings
- Game Bar: Win+Alt+R starts/stops recording a clip, Win+Alt+M toggles microphone during recording; Microsoft says to make sure computer sounds are included. — [Microsoft Support: Record your screen with Xbox Game Bar](https://support.microsoft.com/en-us/windows/record-your-screen-with-xbox-game-bar-5328cd25-9046-4472-8a14-c485f138802c)
- Game Bar mic problems are usually fixed by allowing Game Bar in Settings > Privacy & security > Microphone, and by picking the right input in Game Bar's audio settings. — [Microsoft Q&A](https://learn.microsoft.com/en-us/answers/a/5609003), [Guiding Tech](https://www.guidingtech.com/fix-windows-xbox-game-bar-mic-not-working)
- Game Bar works only with specific app windows, not File Explorer or the desktop (community reply). — [Microsoft Tech Community](https://techcommunity.microsoft.com/discussions/windows10space/the-best-screen-recorder-for-windows-10-pc-that-supports-audio-input/4248556/replies/4248585)
- User report: Game Bar capture does not pick up the user's own voice when other apps are using the mic; no cause or fix given. Windows 10 era. — [WindowsPhoneInfo thread](https://www.windowsphoneinfo.com/threads/xbox-game-bar-capture-feature-does-not-pick-up-my-own-voice-when-other-apps-are-using-my-mic.1016686/)
- Clipchamp screen recorder: Microsoft documents it as a Chrome/Edge browser-based recorder (Chrome 74+, Edge 79+), where you choose what to share and whether to include system audio; a Clipchamp blog says mic audio works with the browser tab option, and states a 30-minute limit for recordings with audio (marketing blog, unverified against Microsoft docs). Tenant admins can disable screen recording on work accounts. — [Microsoft Support: Clipchamp screen recording](https://support.microsoft.com/en-us/clipchamp/how-to-make-a-screen-recording), [Microsoft Support: Clipchamp permissions](https://support.microsoft.com/clipchamp/troubleshoot-camera-microphone-and-screen-recording-permissions-in-clipchamp), [Clipchamp blog](https://clipchamp.com/en/blog/how-to-screen-record-audio)
- Chrome's getDisplayMedia/extension route: tab audio and mic are separate streams that have to be combined, and combining them has known difficulties in extensions. — [Chromium extensions group](https://groups.google.com/a/chromium.org/g/chromium-extensions/c/JI7AW48PxGs/m/QZ69ZIx1AgAJ)

### Inferences
- Simplest Windows route for a non-technical user in under 15 min: open the web app in Chrome, press Win+G, Capture widget, confirm mic on, then Win+Alt+R; speak and use the app; Win+Alt+R to stop. File lands in Videos\Captures as .mp4 (from my knowledge, not sourced here). Test 20 seconds first for audible voice and working speech recognition.
- macOS (not sourced, Apple page could not be fetched): Cmd+Shift+5 offers screen recording with a Microphone option in Options; system audio is NOT captured natively without a virtual audio driver. QuickTime Player "New Screen Recording" is equivalent. Output is .mov. The demo only needs voice, so system audio is not required. Only applicable if the owner has a Mac, which is unlikely.
- OBS and Loom were not researched; they require installation/sign-up and are not the fastest route tonight.
- Desktop operating systems (Windows shared-mode audio) generally let two apps read the same mic, unlike Android's one-active-app policy; this is my background knowledge and the Game Bar forum report above shows exceptions. The test settles it.
- If speech recognition and the recorder do clash on the laptop too, use the same fallback: silent screen capture plus separate voice-over.

### Gaps
- No source confirms whether Chrome Web Speech recognition and Game Bar/OBS can share the same mic on desktop at once.
- OBS docs, Loom, Zoom local recording, macOS Cmd+Shift+5 and QuickTime Apple pages were not retrieved (Apple site blocked in this container; budget used).
- Game Bar file location, default format and bitrate not verified in an official source.

## 3. iPhone (brief)

### Takeaway
iPhone's built-in recorder can include the mic through a Control Center toggle. Same mic-contention question applies to Safari speech recognition, which was not found documented. The owner is likely on Android, so this is low priority.

### Cited Findings
- Add Screen Recording in Settings > Control Center; long-press the record button and tap the Microphone icon so it reads "Microphone On". — [Apple Support: Record the screen on iPhone](https://support.apple.com/en-gb/ht207935), snippet via search; [MacRumors voiceover guide](https://www.macrumors.com/how-to/give-your-iphone-screen-recording-a-voiceover/)
- Anecdotal: with mic on, audio output may move from speaker to earpiece; DRM content is not captured. — [AppleVis forum](https://applevis.com/forum/ios-ipados/screen-recording-2), [SlashGear](https://www.slashgear.com/1576817/why-have-screen-recording-no-sound-iphone-troubleshoot)

### Inferences
- iPhone outputs .mov (H.264/HEVC); ffmpeg reads it fine. Not sourced.

### Gaps
- Safari/Chrome-on-iOS speech recognition combined with screen-recording mic was not found.

## 4. Output formats, file sizes, and ffmpeg handling (VFR, sync)

### Takeaway
Everything common (.mp4, .mov, .mkv, .webm with H.264/HEVC/VP9 + AAC/Opus) is readable by ffmpeg. Screen recordings are often variable frame rate; standard practice is to resample to constant frame rate with the fps filter before editing. A 3-minute 1080p recording is roughly 50-250 MB depending on bitrate, so it is above WhatsApp's normal-video limit but fine as a document.

### Cited Findings
- Screen capture frequently yields variable-frame-rate video; players cope but editors drift, e.g. audio drifting out of sync in Premiere with a fixed-fps timeline; the usual fix is to convert VFR to constant frame rate. — [Adobe community FAQ on VFR](https://community.adobe.com/t5/Premiere-Pro/FAQ-How-to-work-with-Variable-Frame-Rate-VFR-media-in-Premiere/td-p/10348229)
- ffmpeg-user list: the mov/mp4 muxer does not support true VFR (duplicates frames), mkv may avoid this. — [ffmpeg-user thread](https://ffmpeg.org/pipermail/ffmpeg-user/2020-July/049455.html)
- Audio speeding or drifting in screen recordings is typically from dropped/duplicated frames, not a bad audio track. — [ffmpeg-user thread](https://lists.ffmpeg.org/pipermail/ffmpeg-user/2020-March/047635.html)

### Inferences
- Size estimates (my arithmetic, not sourced; phone recorder bitrates were not verified): 3 min = 180 s. At 4 Mbps video ~ 90 MB; 8 Mbps ~ 180 MB; 12 Mbps ~ 270 MB; add ~3 MB for AAC at 128 kbps. 720p recordings are usually lower bitrate (roughly 30-100 MB). Phone screen recorders on mostly static UI often produce lower real bitrates than the cap, so 40-150 MB is the likely range.
- Tested in this container (ffmpeg 6.1.1, synthetic clips, not a real VFR phone file): `-vf fps=30` yields 30/1 avg frame rate; `adelay=1500|1500` offsets a voice track; `loudnorm` works; `-shortest` trims to the shorter stream; .webm (VP9) input re-encodes to H.264 fine; `-fps_mode vfr` is the current spelling replacing `-vsync`. Commands that worked:
  - Normalise screen recording: `ffmpeg -i in.mp4 -vf fps=30 -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k out.mp4`
  - Lay voice-over on silent video with a 1.5 s delay: `ffmpeg -i screen.mp4 -i voice.m4a -filter_complex "[0:v]fps=30[v];[1:a]adelay=1500|1500,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k -shortest -movflags +faststart out.mp4`
- Phone VFR can also be checked with `ffprobe -show_entries stream=r_frame_rate,avg_frame_rate`; a mismatch signals VFR.
- Pick 1080p if the demo text is small; 720p is adequate for upload speed and smaller files. Vertical (portrait) phone video is fine but will need letterboxing/pillarboxing if a 16:9 deliverable is needed.

### Gaps
- No official ffmpeg documentation page was fetched for fps/fps_mode behaviour; the syntax was verified only by running it locally on synthetic input.
- Real bitrates/frame-rate behaviour of Redmi/Samsung recorders not sourced.
- A truly VFR phone file was not available to test drift.

## 5. Hand-over routes (India, restricted-network assistant)

### Takeaway
For quality and simplicity: send the original file as a document over WhatsApp/Telegram to the owner themself is useless to the assistant, so the real question is how the assistant gets bytes. The strongest realistic options are (1) the chat's own file upload, if the interface allows video of this size (not verified), and (2) a GitHub route: github.com and release/raw hosts were reachable from this container while Google Drive, YouTube, WeTransfer, Telegram and common file-drop hosts were blocked. A GitHub web upload is capped at 25 MiB per file, so use a release asset (under 2 GiB) or compress to under 25 MiB.

### Cited Findings
- WhatsApp: documents up to 2 GB; ordinary video limit 100 MB / 720p on fast connections (64 MB / 480p on slow); ordinary media is compressed, with HD toggle available; an older FAQ page quoting 16 MB is outdated. — [WhatsApp FAQ: How to send media](https://faq.whatsapp.com/453914586839706/), [Dropbox summary](https://www.dropbox.com/resources/send-large-videos-on-whatsapp)
- Sending a video as a Document avoids compression per third-party guides; WhatsApp's own pages (via snippets) do not explicitly say this. — [Dropbox](https://www.dropbox.com/resources/send-large-videos-on-whatsapp), [Lilach Bullock 2026 guide](https://www.lilachbullock.com/?p=188183)
- Telegram: 2 GB per file for free accounts; "Send as File" reportedly avoids compression (not confirmed from an official Telegram source). — [fast.io](https://fast.io/resources/telegram-file-size-limit/), [Android Central](https://www.androidcentral.com/telegram-adds-support-profile-videos-chat-thumbnails-and-file-sharing-limits)
- Gmail attachments: 25 MB total; larger files go as Google Drive links. — [Gmail Help](https://support.google.com/mail/answer/6584?hl=en-uk)
- WeTransfer free: up to 3 GB per transfer, limited transfers per month; link expiry sources conflict (3 days vs 7). — [WeTransfer plan limits](https://wetransfer.com/help-center/subscriptions/plan-limits), [Smash comparison](https://fromsmash.com/wetransfer/limits)
- Google Drive: "Anyone with the link" works, but large files may show "can't scan for viruses, Download anyway" interstitial, which breaks plain curl downloads; Drive's scan limit cited as 100 MB on the official security page (other sources say 25 MB). — [Google Drive Help: security](https://support.google.com/drive/answer/141702), [Latenode thread](https://community.latenode.com/t/how-to-bypass-virus-scan-warning-for-large-files-in-google-drive/21799)
- GitHub: regular git pushes block files over 100 MiB (warning at 50 MiB); browser upload limited to 25 MiB per file; release assets limited to under 2 GiB per file with no total cap. — [GitHub Docs: About large files](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github), [GitHub Docs: Distributing large binaries (German/Japanese versions)](https://docs.github.com/cn/github/managing-large-files/distributing-large-binaries), [Community discussion 61733](https://github.com/orgs/community/discussions/61733)

### Inferences
- Network reachability test from this research container (HTTP status via curl through the agent proxy): github.com reachable, raw.githubusercontent.com reachable (301), objects.githubusercontent.com reachable (404 at root), pypi.org 200. drive.google.com returned proxy 403; www.youtube.com, wetransfer.com, telegram.org, transfer.sh, catbox.moe and file.io all failed to connect. The assistant's container may differ, but the same proxy policy appears to apply. So Drive, YouTube, WeTransfer and Telegram links are likely NOT usable by the assistant; do not rely on them without asking the assistant to test first.
- Ranking for a non-technical Indian user tonight:
  1. Direct chat upload of the video file to the assistant (zero setup, original quality) if the chat UI accepts a file of that size; limit unknown, try it first. If it rejects, compress on the phone (WhatsApp "send to self" is not helpful) or trim.
  2. GitHub release asset or a small file in a repo: requires a GitHub account and a browser. The mobile browser upload route is limited to 25 MiB per file in a repo, which a 3-minute 1080p recording will usually exceed; a 720p recording or the narration audio alone (m4a, about 3-5 MB) fits easily. Release assets accept up to 2 GiB but creating a release via the mobile web UI is fiddly for a non-technical user. The assistant can then fetch with `gh`/curl, since github.com is reachable.
  3. Split delivery: upload the voice-over audio (small) through the GitHub web UI or chat, and keep the screen recording at small size.
  4. Google Drive "Anyone with link" is the easiest for the human and keeps original quality, but is likely blocked for the assistant and has the large-file warning page.
  5. WhatsApp-as-document and Telegram keep quality for human recipients but cannot reach the assistant container.
  6. YouTube unlisted recompresses video and download needs a blocked host; worst for quality.
  7. Email: 25 MB cap makes it unsuitable for the video.
- Practical approach to keep size down without hurting readability: record at 720p or lower if the phone offers a setting, keep the demo under 3 minutes; if the file exceeds the chat upload limit, send it as a link only after the assistant confirms the host is reachable.

### Gaps
- Chat upload size and video-type limits of the interface the user and assistant share: not found, needs checking by the caller.
- WhatsApp FAQ and Telegram official pages could not be fetched directly; facts come from search snippets of official pages plus third-party sources.
- WhatsApp document mode being truly lossless for video was not confirmed from an official statement.
- Reachability of Drive/YouTube/WeTransfer from the assistant's actual container was only tested from this research container.
- Current (Nov 2026) Google Drive virus-scan threshold is inconsistent between sources.

## 6. Fallback: narration only (voice memo) plus the existing silent screen recording

### Takeaway
Easiest and most robust: record the voice in the phone's voice recorder app while watching the silent screen recording, then send the small audio file. The assistant syncs it with ffmpeg using a start offset or a marker. Audio files are small and fit over any route, including GitHub web upload.

### Cited Findings
- No official source retrieved for voice memo formats; the only relevant cited basis is the ffmpeg behaviour in section 4 and the general advice that dropped-frame/VFR issues, not audio, cause drift (see [ffmpeg-user thread](https://lists.ffmpeg.org/pipermail/ffmpeg-user/2020-March/047635.html)).

### Inferences
- Format: whatever the phone's voice recorder produces is fine (m4a/AAC, mp3, amr, wav, opus/ogg, 3gp); ffmpeg reads all of these. Prefer m4a or wav; avoid amr/3gp if the app offers a choice since quality is lower. Samsung Voice Recorder typically saves m4a and Google Recorder offers an export; unverified here.
- How to record narration: play the silent screen recording (or the web app) on a second screen/device or just narrate from a script, starting with a clear marker: say "3, 2, 1, go" and clap once right as the screen recording starts (or as the first action begins). The assistant finds the clap/tone in the waveform and aligns it to the first on-screen action, or the owner states "I started speaking N seconds after tapping record".
- Sync method for the assistant: measure the delay, then use `adelay=<ms>|<ms>` (positive delay) or `-ss <seconds>` on the audio input to trim lead-in; use `-shortest` or `apad` to match the length; normalise with `loudnorm`; and `fps=30` on the video first. If the voice runs a bit long or short against the picture, stretch with `atempo` (0.5 to 2.0 range) or hold the last frame with `tpad=stop_mode=clone`; verify by spot-checking a few action points. These ffmpeg filters were exercised in section 4 on synthetic input; the clap-detection step was not tested.
- If the owner narrates in one take while watching the video, drift is minimal and a single offset is enough; for drift over 3 minutes the assistant can cut the audio into segments aligned to on-screen events.
- Lip-sync is not an issue because the video is a screen capture with no face.

### Gaps
- No official documentation for Samsung/Redmi voice recorder output formats retrieved.
- Clap-alignment procedure was not tested on a real recording.
