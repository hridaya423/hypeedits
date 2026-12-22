# Scout B: hype-edit music (everything except Pixabay and Mixkit)

Written 21 Dec 2026.

## Verdict

Use **PYTI, "I Wanna Dance" (official Instrumental), NCS**, drop at **51.215 s**. It is 150.00 BPM, has no vocals in the instrumental, and goes to near silence before the drop.

Two limits apply to all five picks:

- **Nobody has listened.** Levels, times and tempo are measured. Character ("dark", "dubstep") comes from earshot. Vocal checks come from whisper (tiny.en), which can miss or invent short words.
- **No track has a clear 1/4 to 1/32 snare roll** in the build I measured. Add one in the edit if the film needs it. No track read as "aggressive phonk drop" on earshot (best: hitem, z +2.0, "weak").

**NCS condition:** free only for an independent creator's own content. If this film is for a company, product or brand, four of the five need a paid licence; only number 3 does not fall under that rule.

## Ranking

| # | Title, artist | BPM | Key | Length | Jump at drop (3 s LUFS before → after) | Main weakness |
|---|---|---|---|---|---|---|
| 1 | "I Wanna Dance" (Instrumental), PYTI | 150.00 | B minor | 3:41 | −15.2 → −6.5 (**+8.7**); +16.6 against 6–3 s before | Intro is a filtered pulse, more techno than eerie |
| 2 | "Hyperphantasia", Everen Maxwell | 115.00 | E minor | 3:59 | −11.2 → −4.1 (**+7.1**, short of 8; lower the build 2 dB) | Heavily clipped master (+4.9 dBTP) |
| 3 | "Be Quick Or Be Dead", Karl Casey @ White Bat Audio | 142.00 | not stated | 3:36 | −28.6 → −7.4 (**+21**) | No riser; darksynth, less bass weight in character |
| 4 | "Pain", Max Brhon | 105.00 | G minor | 3:44 | −30.8 → −15.0 (+16; the first 3 s of the drop are the quietest drop here) | Build is a decay; drop section starts restrained; possible vocal chop |
| 5 | "Noel Electra", Everen Maxwell | 125.00 | F# minor | 3:23 | about +15 (−22 → −7 dB RMS) | Only 7.9 s of intro, no build |

BPM of 1–4 is measured from onsets in the drop (coherence 0.89–0.96) and agrees with NCS's listed tempo (150, 115, 105; White Bat states none). Noel Electra fits 125.01 with lower coherence (0.60); NCS lists 125. Keys are NCS's listing.

## Pages, licence and Content ID

| # | Page | Licence | Content ID |
|---|---|---|---|
| 1 | https://ncs.io/iwannadance | NCS usage policy | See below |
| 2 | https://ncs.io/hyperphantasia | NCS usage policy | See below |
| 3 | https://www.youtube.com/watch?v=0DM9A3ZraKQ, licence: https://whitebataudio.com/pages/license-agreement | White Bat Audio "Free Music" licence | Claims on YouTube without credit |
| 4 | https://ncs.io/mbpain | NCS usage policy | See below |
| 5 | https://ncs.io/noelelectra | NCS usage policy | See below |

### NCS, verbatim (https://ncs.io/usage-policy, read 21 Dec 2026)

> "NCS music is free for independent creators to use in their own videos and streams."
> "You can use NCS music for free if you're an independent creator: a person or a small group making content for your own channel or personal brand."
> Where: "YouTube, Twitch, Facebook, Instagram, Snapchat, TikTok and other sites for user-made content."
> Not allowed: "Uploading the music on its own (visualisers, music players, lyric videos), releasing or selling it, or changing it beyond cutting it to fit."
> "Credit the artist and track in your description." "On TikTok, Instagram and YouTube Shorts, tag @nocopyrightsounds and add #ncs."
> Needs a licence: "A brand's or business's own content or ads" and "Film, TV and other media: Anywhere outside the online platforms above."

- X, Reddit and LinkedIn are not named. I read them as "other sites for user-made content"; that is my reading.
- **Editing:** cut only. No time-stretch, no pitch shift, no remixing.
- **Content ID:** the policy links a claim checker ("Got a copyright claim?"), so claims happen. I did not verify registration per track.
- The formal terms (https://ncs.io/terms) override the policy where they differ. I could not extract their text from the page.

Credit (from the track page), for number 1:

```
Song: PYTI - I Wanna Dance [NCS Release]
Music provided by NoCopyrightSounds
Free Download/Stream: https://ncs.io/iwannadance
```

For the others, press "Copy credit" on the track page.

### White Bat Audio, verbatim

> "Condition 1 - You Must Credit White Bat Audio. Credit must be given to White Bat Audio or Karl Casey when using White Bat Audio music in your projects." "“Music by Karl Casey @ White Bat Audio” or Music: ‘Track Name’ by Karl Casey @ White Bat Audio”"
> "When publishing on YouTube, a credit must be placed in the video description or your video will be receive a copyright claim."
> "Condition 2 – Do Not Turn on Content ID Matching or Claim Any Copyright for Yourself"
> "Condition 3 – Your Project Must Be an Original Piece of Content. White Bat Audio music can only be used in original creative works."

The file in `src/` is audio taken with yt-dlp from the artist's YouTube video, so it is lossy twice. Get the official file from whitebataudio.com before the final mix.

## Edit maps (source times in seconds)

Grid: downbeat n = offset + n × (240 / BPM). Jumps and drop times were measured on the files in `src/`. Drop times are to 5 ms.

### 1. "I Wanna Dance" (Instrumental): 150.00 BPM, first downbeat 0.015, bar 1.600 s

| Part | In | Out | What is there |
|---|---|---|---|
| Quiet intro | 0.015 | 6.415 (or 8.015) | −23 dB steady pulse, no sub |
| Build | 44.815 | 48.415 | filter closes and level falls, −13 to −35 dB |
| Near silence | 48.415 | 49.615 | −38 to −52 dB |
| Pickup stabs | 49.615 | 51.215 | −17 dB, no sub |
| Last hit before drop | 50.52 | | |
| **Drop downbeat** | **51.215** | | −4 dB, sub −5 dB |
| Strongest 8 bars | 51.215 | 64.015 | |
| Second variation | 64.015 | 76.815 | fill near 62.4 and 75.2 |
| Stop | 76.815 | 80.0 | decays by itself; or hard cut at 76.815 |

- About 45 s film: 0.015–6.415, then 44.815–76.815 (38.4 s total). Add 6.4 s of intro, or append the ending 212.815–216.84, to reach 43–45 s.
- Spare second drop: **147.215** (riser 140.815–146.015 with sub returning from 143.6, stabs to 147.215, last hit 146.52; strong to 172.815, variation at 163.215). Its jump against the 3 s before is only +4.6 dB, so mute or lower the riser's last bar.
- Track ending: stabs at 213.81, 214.01 and 214.21, ring out, below −40 dB at 216.84.

### 2. "Hyperphantasia": 115.00 BPM, first downbeat 0.531, bar 2.087 s

| Part | In | Out | What is there |
|---|---|---|---|
| Quiet intro | 116.705 | 125.053 | −12 to −15 dB, sub −50 dB (only about 10 dB under the drop) |
| Sparser alternative | 104.879 | 109.053 | −18 to −26 dB |
| Build | 150.792 | 156.95 | riser, −11 dB, sub gone |
| Gap | 156.95 | 159.03 | −17 dB, sub −68 dB; cut the last beat to zero |
| Last hit before drop | 158.10 | | |
| **Drop downbeat** | **159.140** | | −2 dB; measured 159.139 |
| Strongest 8 bars | 159.140 | 175.836 | |
| Second variation | 175.836 | 192.531 | |
| Stop | 223.836 | | hard cut here; the source rings to 232.0 |

About 45 s film: 116.705–125.053, 150.792–159.140, 159.140–186.3. Bar lines match, so both joins fall on a downbeat.

### 3. "Be Quick Or Be Dead": 142.00 BPM, first downbeat 0.012, bar 1.690 s

| Part | In | Out | What is there |
|---|---|---|---|
| Quiet intro | 77.758 | 84.519 | −18 to −30 dB, sub falling to −95 dB |
| Near silence (the "build") | 84.519 | 87.70 | −32 to −49 dB |
| Last hit before drop | 79.18 | | then only a 0.2 s swell from 87.70 |
| **Drop downbeat** | **87.900** | | −4 dB, sub −6 dB; full band 87.899, low band 87.894 |
| Strongest 8 bars | 87.900 | 101.421 | |
| Second variation | 114.463 | 127.984 | dips to −11 dB, returns at 121.2 |
| Stop | 209.16 | 213.0 | last big hit at 209.16, rings out to 213 |

There is no real build. Make one with a snare roll and riser over 84.5–87.9, then about 30 s of drop from 87.9 and the ring-out from 209.16.

## Left out

| Track or pool | Reason |
|---|---|
| Desembra, "Hit 'Em" (NCS) | Good drop at 6.959 (+17 dB), but sung lines from 51.7 s and an old spoken sample at 102–113 s of unknown origin |
| Conrad Taylor & Alessia Labate, "Action" (NCS) | Vocals |
| "I Wanna Dance" original, Max Brhon "AI", "Cyberblade" | Words detected by whisper; "Cyberblade" also reads corporate on earshot |
| Scott Buckley, Punch Deck | Already used, or searched in the earlier rounds |
| free-stock-music.com | First result page of 16 queries: mostly ShareAlike, disputed CC BY/NC-ND (Alex-Productions) or weak |
| TheFatRat | YouTube only |
| Ross Bugden, Savfk | Cinematic orchestral (earlier rounds); not screened again |
| Free Music Archive, ccMixter, archive.org | Queried listings only (FMA search returned no results to a script, ccMixter returned stems and remixes); nothing downloaded or screened |
| Uppbeat, YouTube Audio Library mirrors, Freesound loops | Not checked |

Screened by script: about 35 tracks (NCS and White Bat Audio; one free-stock-music file failed to process). NCS's full 2,024-track list was filtered by metadata first.
