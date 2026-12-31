# Tube Skills

Agent skills and production tools for YouTube creators. Research a topic, write the opening, plan shots, and build editable animations.

**从一张图开始**　[一张图生成动画](image-to-animation/) · [中文使用指南](image-to-animation/references/guide.md) · [分镜与动画指令](image-to-animation/SKILL.md)

## Animation and film

| Workflow | When to use it |
| --- | --- |
| [Image to Animation · 一张图生成动画](image-to-animation/) | Start with a photo or illustration. Plan a sequence, test the hardest two seconds, and adjust timing, reflections, and camera cuts. Includes three editable Three.js scenes and five experiments. |
| [Surreal Short Film · 超现实短片](surreal-short-film/) | Turn a story idea into a shot plan, build scenes in Blender, and check picture, sound, and delivery settings. |
| [Cinematic AI Music Video · 电影级 AI 音乐 MV](cinematic-ai-mv/) | End-to-end AI music video workflow: climax cold-start & Demucs/Whisper audio lock, 0-cost 4-view character consistency, 4 physical pitfall rescues, 2-stage dry-vocal lip-sync with FFT sync, native 9:16 art calligraphy subtitles, and 6-gate 24fps QA. |
| [Gemini Neon Animation](gemini-neon-animation/SKILL.md) | Build WebGL animations with Gemini 4 Neon. Export a standalone HTML scene and a 1080p MP4. Start with the [copyable prompt](gemini-neon-animation/prompts/copy-paste-prompt.md). |
| [Gemini Neon Cinematic](gemini-neon-cinematic/SKILL.md) | Animate hand-drawn 2D scenes with ink lines, painted backgrounds, and character acting on twos. |
| [Gemini Neon Documentary](gemini-neon-documentary/SKILL.md) | Combine archival photographs, a moving evidence board, illustrated reconstructions, and narration. |
| [Gemini Neon Video Cloner](gemini-neon-video-cloner/) | Study the timing and layout of a motion graphics reference and adapt the design to a new brand. |

See the individual Gemini Neon templates for rendering requirements and optional Gemini TTS and Google Lyria audio setup. Keep local keys in `.env` and out of Git.

## YouTube research, titles, and scripts

| Task | Skill |
| --- | --- |
| Define a five-ring audience and choose a content mix | [Audience Bullseye Builder](youtube-audience-bullseye-builder/SKILL.md) |
| Find timely topics that fit the channel | [Trend Jacking Finder](youtube-trend-jacking-finder/SKILL.md) |
| Spot competitor videos performing above their channel baseline | [Competitor Outlier Pulse](youtube-competitor-outlier-pulse/SKILL.md) |
| Compare stronger and weaker uploads to find patterns | [Channel Deep Analysis](youtube-channel-deep-analysis/SKILL.md) |
| Write and score titles for clarity, specificity, and click intent | [Title Strategist](youtube-title-strategist/SKILL.md) |
| Build a hook, pacing plan, visual beats, and payoff | [Retention Script Builder](youtube-retention-script-builder/SKILL.md) |

### Shared YouTube helper

Keep [`_shared`](_shared/scripts/youtube_growth_automation.py) alongside the six `youtube-*` folders. Their commands use relative paths for data collection, scoring, and reports. The animation examples run independently of this helper.

The helper uses the Python standard library. For optional transcript collection, run

```bash
pip install youtube-transcript-api
```

For live YouTube search and channel collection, set a YouTube Data API key in your shell. In PowerShell, use

```powershell
$env:YOUTUBE_API_KEY="your_api_key_here"
```

## More production resources

- [Stickman 2D Studio](plugin/stickman-2d-studio/) includes a story-planning skill and a 2D stickman animation skill.
- [Long-form starter kit](gemini-neon-longform-starter-kit/) covers visual direction, audio sync, thumbnails, and final review.
- [Zelva 风格全自动动画流水线实操手册](Zelva风格全自动动画流水线_实操手册.md) provides a Chinese production walkthrough.
