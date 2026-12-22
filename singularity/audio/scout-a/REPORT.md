# Scout A: Pixabay and Mixkit music for the singularity hype edit

**Pick Void Protocol.** It has the only large quiet-to-slam contrast here with no Content ID flag. None of these is true phonk, and none of the top 3 has a confirmed snare roll, so plan to add the roll (1/4 to 1/32) and the pre-drop silence in the edit.

Screened: 60 Pixabay tracks and 6 Mixkit tracks by script (level, 30-90 Hz sub, drop jump, onsets, crest), then earshot on the best ones. No Mixkit track made the top 5.

How to read the claims: times, levels, BPM and jumps are **measured**. Genre tags and match scores are **earshot's model guesses**. Nobody has listened to these with ears. Keys are a chroma estimate and weak where noted.

## Ranking

All five are from Pixabay. Each track page reads, verbatim: **"Free for use under the Pixabay Content License"**. Content ID and AI flags come from Pixabay's own page data (`hasYoutubeContentId`, `isAiGenerated`; all five read AI = false, which is the uploader's declaration).

| # | Title / artist | Page | Content ID | BPM | Key (est.) | Length | earshot "aggressive phonk drop" forced choice* |
|---|---|---|---|---|---|---|---|
| 1 | Void Protocol / JaseWhatson | https://pixabay.com/music/electronic-void-protocol-473030/ | **No** | 100.00 | D# (minor/major tie) | 4:05 | 1% (tags: techno, futuristic) |
| 2 | Industrial Glitch Terror / ECO-ART | https://pixabay.com/music/dubstep-industrial-glitch-terror-559395/ | **Yes** | 150.00 | E minor (weak) | 2:37 | 67% (dubstep, drum and bass) |
| 3 | Sandbreaker / Denys_Brodovskyi | https://pixabay.com/music/future-bass-sandbreaker-379630/ | **Yes** | 128.00 | G minor | 2:08 | 8% (dubstep, future bass) |
| 4 | Soulsweeper / ItsWatR | https://pixabay.com/music/dubstep-soulsweeper-252499/ | No | ~150 | unclear | 3:32 | 6% (dubstep; snare roll tagged) |
| 5 | Hard Aggressive Techno / DELOSound | https://pixabay.com/music/techno-trance-hard-aggressive-techno-421103/ | **Yes** | 113.33 | B major / G# minor (weak) | 3:06 | 96% (drum and bass, techno) |

*Alternatives offered were "corporate background music" and "lo-fi beat". earshot returned "no match" on the absolute score for every track, so the percentages only compare those three phrases. Do not read them as quality scores.

**Content ID "Yes"** means an upload to YouTube can draw a claim. Pixabay offers a licence certificate per track to dispute it; X and TikTok behaviour is unverified.

Pixabay licence summary (https://pixabay.com/service/license-summary/), verbatim: "Subject to the Prohibited Uses (see below), the Content License allows users to: Use Content for free / Use Content without having to attribute the author (although giving credit is always appreciated by our community!) / Modify or adapt Content into new works". Prohibited: "You cannot sell or distribute Content ... on a Standalone basis", trademark content used commercially, immoral or illegal use, misleading use, and use as part of a trade mark.

## Edit maps

Times are seconds in the source file. "Drop jump" is K-weighted level, 3 s after against 3 s before, and 8 s after against 8 s before.

### 1. Void Protocol
- **Beat grid:** BPM 100.00, first downbeat 0.050 s, bar 2.400 s. All three main drops land on this grid.
- **Quiet intro:** 129.65 to 134.45 (-29 to -34 dB, sub almost absent). Sparse pad.
- **Build:** 134.45 to 139.25, a gentle swell (-34 to -22 dB). **No drums and no roll**; add them.
- **Last hit before drop:** none. The pad runs straight in, so cut to silence about 139.00 to 139.25.
- **Drop downbeat:** **139.260** (kick transient; grid line 139.250). Jump +13.4 dB (3 s), +18.3 dB (8 s).
- **Strongest 8 bars:** 144.05 to 163.25 (about -8.5 LUFS, flat within 0.6 dB).
- **Second variation:** 196.850 to 216.05, the next drop after a break (+13 dB / +14 dB). It is close in character to the first; variation inside a drop is small.
- **Stop:** hard cut on any bar line (for example 163.25), or ring out 235.25 to 239.5.
- **Other quiet bed:** 186.45 to 196.85 (10.4 s, about -23 dB, no sub), then 196.850.
- **Example 43 s cut:** 129.65 to 173.0 (9.6 s before the drop, 34 s after).

### 2. Industrial Glitch Terror
- **Beat grid:** BPM 150.00, downbeat offset 0.080 s (anchored on 118.480), bar 1.600 s. Earlier sections do not sit on this grid, so stay inside 109 to 144.
- **Quiet intro:** 109.20 to 113.28 (-20 to -28 dB, sub under -49 dB).
- **Build:** 113.28 to 118.48, rising swell (-26 to -14 dB, sub -44 to -18 dB). Onset density climbs; a true snare roll is not confirmed.
- **Last hit before drop:** about 118.25 (small bump). Pre-drop is not silent; cut 118.20 to 118.48.
- **Drop downbeat:** **118.480**. Jump +8.4 dB (3 s), +11.4 dB (8 s).
- **Strongest 8 bars:** 118.48 to 131.28.
- **Second variation:** 131.28 to 144.08.
- **Stop:** 144.08 (level falls about 7 dB), or ring out to about 156.
- **Risks:** true peak +1.4 dBTP, so turn it down before encoding. The tag list reads like a generator prompt ("Terrifying Growling Reese", "Powerful Energy Drops"). Pixabay does not flag it as AI, but I would check the uploader before using it.

### 3. Sandbreaker
- **Beat grid:** BPM 128.00, downbeat offset 0.970 s (anchored on 14.095), bar 1.875 s. The 75 s drop is within 15 ms of the same beat grid, half a bar off the bar line.
- **Quiet intro:** 2.85 to 8.47 (about -15 to -20 dB, plucked and pad-like by earshot's tags, no sub). A 0.9 s gap sits at 1.90.
- **Build:** 8.47 to 14.095, with a 0.8 s gap at 9.60 and a riser around 11.9. No clear roll.
- **Last hit before drop:** about 13.0 (unconfirmed); the level dips to -25 dB at 14.09.
- **Drop downbeat:** **14.095**. Jump +9.4 dB (3 s), +10.2 dB (8 s).
- **Strongest 8 bars:** 14.095 to 29.095 (about -5.4 LUFS, sub -4.5 dB).
- **Second variation:** 29.095 to 44.095 (sub pattern thins), or the second drop at **75.020** after the stop-and-stutter section 60.0 to 75.0.
- **Stop:** hard cut on a bar line, or the natural ring out from 120.0 to 127.0.
- **Risks:** heavily clipped (878 runs; true peak +0.8 dBTP). earshot hears vocal chops; speech probability is 0.01 to 0.02, but check by ear that there are no words.

## Notes on 4 and 5
- **Soulsweeper:** the best snare roll and stop-gaps (roll tagged 138 to 144; 2-bar gap 169.6 to 173.1; drop 173.100, +8.6 dB over 3 s but only +2.3 dB over 8 s). Clipped.
- **Hard Aggressive Techno:** near-silent 2 s gap with sub gone (136.2 to 138.3), then drop **138.380** (+9.9 dB). The build before it is flat, not eerie.

## Rejected worth knowing
- **Night Club (AtlasAudio, 617593):** +19 dB jump at 15.8, but reads as house/tech house.
- **Phonk Aura (ARPMedia, 588480):** real phonk shape with a +10 dB drop at 18.23, but earshot detects singing at 7.6 to 16.8.
- Most phonk results jumped under 7 dB or had no quiet opening.
- **Not screened:** tracks Pixabay flags as AI were excluded before download.
