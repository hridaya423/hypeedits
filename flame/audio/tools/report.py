import json
F=json.load(open('tools/final.json')); K=json.load(open('tools/kit.json'))
T={'288546':16.667,'182190':37.138,'283713':15.143,'340113':12.393,'321023':39.160}
def curve(i):
    r=F[i]['rows']
    return '\n'.join(f"{a:>3}-{min(a+7,len(r)-1):<3}  "+' '.join(f'{v[0]:>4.0f}' for v in r[a:a+8]) for a in range(0,len(r),8))
M=[('288546','Choir - Dark Trap with Ghost ship','47643651 (no profile text)','130.00','65, clap on beat 3','0.054','1.846',
'Silent bar 0, then **8 bars of pad only, bars 1-8 = 1.90 to 16.67 s** (about -27 dBFS RMS, no sub at all). Start at 0.05 s for a 16.6 s head.',
'**12 bars: 16.667 to 38.82 s** (bars 9-20). Full until 59.13. Bar 32 (59.13 to 60.98) is a written one-bar stop (-24), then the loudest 8 bars, 60.98 to 75.75.',
'Full power to bar 88, bar 89 (164.37) drops to -34, gone by 166.2. No held chord: hold the last hit yourself or ring it out with reverb.',
'The only one with all of the brief in one file: a still, pitched pad that breaths and a flame can sit on, a 12 dB jump into a long 808 with claps and clear gaps between hits, choir colour, exactly 8 sparse bars. earshot: build "dreamy and ethereal" 3.1 / "dark and tense" 2.8 at 1.2 onsets/s; drop "heavy half-time 808 with space" z +3.6, trap beat z 4.5.',
'A 4-bar loop repeated for 80 bars, so it will not develop. Pixabay marks it low quality (all five carry that mark). earshot "awe" reading is weak (z +0.5).'),
('182190','TremoxBeatz - DEEP & DARK','TremoxBeatz','129.33','65','0.020','1.856',
'**10 bars: 18.58 to 37.14 s** (bars 10-19), -26 to -31, one click per bar, 0.46 onsets/s. The quietest, emptiest build of the five.',
'**12 bars: 37.138 to 59.41 s** (bars 20-31); stays full to bar 107.',
'Hard stop: bar 108 (200.44) falls to -22 then silence. Clean if you cut there.',
'The biggest jump (-23.7 to -7.1 LUFS, +17 dB) and very slow (1.1 onsets/s). earshot drop: "heavy half-time 808" z +3.0.',
'The drop is a brickwalled wall of 808 drone (see its spectrogram): weight, but little space between hits. The click in the build is audible and will fight a quiet breath.'),
('283713','Monumental','Melodigne','127.00','63.5','0.023','1.890',
'**8 bars: 0.02 to 15.14 s** (bars 0-7), quiet strings, -33, 0.18 onsets/s.',
'**12 bars: 15.143 to 37.82 s**; full to 52.93. Written stop bars 28-31 (52.93 to 60.49), then it drops again.',
'Fades out over bars 69-75 (130.4 to 143.6 s).',
'Orchestral hush into a heavy low beat, with a built-in stop for the second breath. earshot drop: "heavy half-time 808" z +3.3.',
'"Awe" reads low (z -1.1); the drop is a flat beat (-12 every bar) more relaxed than massive.'),
('340113','Mystical Trap for Trailer and Teaser','Amurich','140.00','70','0.384','1.714',
'Bars 0-6 = 0.38 to 12.39 s, but only bars 0-3 are sparse (-18 to -23); it is busy from bar 4. Short of the 8-10 bars asked.',
'**12 bars: 12.393 to 32.96 s**; full to 63.81.',
'Best real ending: breakdown bars 37-40 (63.81 to 70.67), two-bar last hit 70.67 to 74.10, tail gone by 75.',
'Reads as trailer: earshot drop "heavy half-time 808" z +2.9, choir z +3.0, highest awe of the dark-trap picks (z +1.5); trap z 3.3.',
'Build is too busy for single breaths; drop is only about 8 dB above it.'),
('321023','Crypt17 - Inverted (witch house)','Crypt17','126.67','63','1.264','1.895',
'**10 bars: 20.21 to 39.16 s** (bars 10-19), -20 to -22, no sub. Not quiet: synth lead at 3 onsets/s.',
'**12 bars: 39.160 to 61.90 s**; full to 272.',
'Low end leaves at bar 143 (272.2), fades over the last 6 s.',
'Dark, slow, cold; drop "awe" z +1.6, the highest here.',
'earshot hears the drop as an ambient synth pad (z 3.5) more than a beat: the weakest impact. Build reads as synth lead / chiptune.')]
o=['# Sound for "You can\'t blow out the sun"','',
'**Music pick: 1, "Choir - Dark Trap with Ghost ship"** (`src/1-choir-dark-trap-288546.mp3`), drop at 16.667 s. Effects: 71 CC0 files in `sfx/`; the weak spot is the gas "whoomph".','',
'**Nobody has listened to any of this.** Tempo, times and loudness are measured; mood, genre and realness are earshot model readings. Listen to picks 1 and 2 before cutting.','',
'Screened: 749 Pixabay search results, 230 downloaded and measured by script, about 75 drops read by earshot, 5 kept. Vocals checked with whisper (base): no words on the five (one other candidate, "Dark Clouds", had a spoken tag and was dropped).','',
'## Music ranking','','| # | Title | Artist | BPM | Drop (s) | Build to drop, LUFS | Content ID | AI flag |','|---|---|---|---|---|---|---|---|']
for n,m in enumerate(M,1):
    f=F[m[0]]; o.append(f"| {n} | {m[1]} | {m[2].split(' (')[0]} | {m[3]} | {T[m[0]]:.3f} | {f['lufs']['build'][0]:.1f} to {f['lufs']['drop8'][0]:.1f} | No | No |")
o+=['','Licence, all five: **Pixabay Content License** (free use, modification allowed, no attribution required; no standalone redistribution). https://pixabay.com/service/license-summary/','',
'Content ID and AI values are Pixabay page data (`hasYoutubeContentId`, `isAiGenerated`) read 22 Dec 2026. The AI value is the uploader\'s declaration and cannot be verified. A Content ID registration can also be added later.','','## Edit maps','',
'Times are seconds in the source file. Bar n starts at offset + n x bar. Drop times are low-band attacks measured at 1-2 ms steps. Every source peaks at or above 0 dBTP: turn it down before mixing. Curves are RMS dBFS per bar, 8 bars a row.','']
for n,m in enumerate(M,1):
    i=m[0]; f=F[i]
    o+=[f'### {n}. {m[1]}',f'- File `{f["file"]}`. Page {f["page"]} . Artist {m[2]}. {f["len"]:.1f} s.',f'- **{m[3]} BPM** (felt {m[4]}), downbeat offset **{m[5]} s**, bar **{m[6]} s**, **drop {T[i]:.3f} s**.',f'- Sparse build: {m[7]}',f'- Full bars: {m[8]}',f'- Ending: {m[9]}',f'- Why: {m[10]}',f'- Against: {m[11]}','','```',curve(i),'```','']
o+=['### Suggested cut on pick 1','',
'Film 0 to 16.6 s = source 0.05 to 16.67 (strike and breaths). Mute about 2.5 s for the dark beat, then place source 16.667 on ignition. 10 bars of drop (16.667 to 35.13) is 18.5 s. Silence for the sun, about 8 s. Total about 46 s. Acts 0-1 run to 18 s in the spec, so either trim the breaths or repeat source bars 1-2 (1.90 to 5.59) at the head.','',
'## Effects','','All from freesound, **licence CC0 1.0** for every file (search filtered to `license:"Creative Commons 0"`). Files are the HQ OGG previews (lossy) converted to 48 kHz 24-bit stereo WAV, trimmed, faded and **peak-normalised to -3 dBFS**, so set levels in the mix (room tone, embers and soft puffs are meant to sit far down). For production-grade blows, download the originals from the page links (needs a freesound login).','',
'"Attack" = ms from file start to the first point within 6 dB of the hit (soft swells read late; beds have none). "Real" = earshot p_real. "Fit" = earshot z against the label.','',
'### Which to use','',
'- Breaths, softest to hardest (same recorder and take series, so raw levels are comparable): `blow-1-soft-a` (-45 dBFS raw peak), `blow-1-soft-b` (-40), `blow-2-medium-a` (-39), `blow-2-medium-b` (-35), `blow-3-hard-a` (-32). The long last breath: `blow-4-long-a` (2.5 s audible). The other candle puffs are short, about 0.2 s. To keep their strengths, restore the raw level differences after normalising. Whisper prints junk ("Huh?", "[Gunshot]") on these; the recordist labels them as candle blows and earshot hears gasp / breath, no words.',
'- Flame flutter: `flame-flutter-c` / `-d` (wick). `-a` / `-b` are a close flicker that earshot reads as wind noise.',
'- **Gas whoomph is weak.** All five have under a third of their energy below 200 Hz; earshot mostly hears hiss and clicks. For ignition weight layer `fireball-c` or `-d` low-passed, or `sub-impact-b`.',
'- Sub weight: `sub-impact-b` (84% below 60 Hz). Heartbeat: `heartbeat-c` (67 bpm); `-b` is low-passed and reads "uncertain".',
'- Flagged realness: `arc-*` and `room-tone-*` read "uncertain" (steady noise does), `rocket-b` is built from jet recordings, `rocket-c`/`-d` have almost no low end (HIMARS extract and model rocket). `rocket-a` / `-b` plus `sun-rumble-a` make the biggest engine.','',
'### Table','','| File | Label | Freesound link | Attack ms | Length s | LUFS | RMS dB | Fit z | Real |','|---|---|---|---|---|---|---|---|---|']
for k in K:
    att='bed' if k['mode']=='bed' else k['attack_ms']
    p=k.get('p_real'); 
    o.append(f"| `{k['file'][4:]}` | {k['label']} | [{k['id']} by {k['author']}]({k['page']}) | {att} | {k['length']} | {k['lufs']:.1f} | {k['rms']} | {k['z']:.1f} | {'' if p is None else f'{p:.2f}'} |")
o+=['','## Not found or not done','',
'- No gas or burner recording with a real deep whoomph.','- No true rocket-engine static test under CC0 that reads as real: the options are a jet-built launch, a HIMARS launch, a model rocket and an afterburner.','- No music pick has all of: sparse build, huge awe drop, and a composed ending. Pick 1 needs its ending made.','- Only Pixabay was screened for music. Its plain script access is blocked (HTTP 403), so it was read through the T3 preview browser; search stopped at its first rate limit.','',
'Scripts and data are in `tools/`.']
open('REPORT.md','w').write('\n'.join(o))
