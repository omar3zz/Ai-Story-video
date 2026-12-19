# FREE-ONLY Production and Failover Standard

**Project:** Beyond the Frame  
**Branch:** beyond-the-frame  
**Policy:** No paid plans, credits, paid APIs, paid render services, or automatic paid fallbacks. Never submit a paid job. A provider is eligible only after its free allowance and current terms are verified.

## Operating principle

The workflow must degrade gracefully, not silently lower quality. If a free provider is unavailable, record the reason, preserve all completed assets, and move to the next approved tier. Do not fabricate footage, voice approval, rights clearance, or successful renders. No service is assumed to provide unlimited free compute or guaranteed uptime.

## Provider tiers

| Stage | Primary free path | Fallback | Hard stop / caveat |
|---|---|---|---|
| Character design and continuity | Blender + MakeHuman/MPFB2 locally; manually approved canonical reference sheet | Krita/GIMP for sheet cleanup; procedural Blender turntable | Do not call the existing MPFB2 blockout final. Any generated image service is excluded unless confirmed genuinely free with no credits/paid entitlement. |
| 3D scenes / assets | Blender procedural modeling, Geometry Nodes, local Eevee render | Free CC0 assets from Poly Haven / ambientCG / BlenderKit free assets (license checked per asset) | Keep asset URLs, license, author, and hashes in manifest. |
| AI image/video | Optional only when a provider offers a verifiable free tier with no paid credits; never required by core pipeline | Replace with Blender camera animation, compositing, parallax, particles, and original procedural effects | No promise of unlimited free AI video. If free quota ends, use procedural production rather than paid fallback. |
| Egyptian Arabic narration | Local TTS candidate only after voice quality and model/dataset/output rights review | Human-recorded narration (user-approved) or subtitle-led version while voice is blocked | Edge-TTS is not treated as commercially cleared by default. Tiny-Voca audition remains unapproved until rights and human review pass. |
| Music / ambience | Original procedural audio with FFmpeg/Python; CC0/CC-BY assets after license verification | Silence / designed sound effects made locally | Never use unlicensed commercial tracks. |
| Editing / subtitles | Remotion + FFmpeg locally or GitHub Actions for lightweight checks | Blender VSE / Kdenlive / Shotcut | GitHub Actions is CI and limited free compute, not an unlimited render farm. Heavy rendering should run locally. |
| Automation / storage | GitHub repo + Actions for validation; local scripts | Colab free runtime for optional experiments only | Colab sessions, GPU availability, and quotas are not guaranteed. Keep local copies and resumable checkpoints. |
| Publishing | Manual YouTube upload with user authorization | Export upload-ready package | No autonomous publishing or account actions without explicit authorization. |

## Failover sequence

1. Verify service availability and free eligibility before each optional external job.
2. If unavailable, do not retry in a paid mode; route to the next free tier.
3. Save every completed output with checksum, source, license, and status.
4. Keep each episode resumable by scene; never rerender approved scenes unnecessarily.
5. Run preflight, asset validation, subtitle checks, audio loudness checks, and final FFmpeg decode validation.
6. A failed release gate blocks publication; it must not be bypassed automatically.

## Episode release gates

- Canonical character sheet approved and hashed.
- Each scene footage approved and linked to the character/episode manifest.
- Arabic voice sample reviewed; voice and dataset/output rights cleared for intended use.
- English subtitles reviewed; timing and readability validated.
- Music/SFX rights recorded.
- Final 16:9 master passes full decode, audio/video duration, frame-rate, and loudness checks.
- Teaser is derived from approved master assets, not a separate inconsistent generation.
- Release package includes master, teaser, SRT tracks, thumbnail, title/description, and production report.

## Current project blockers (2026-12-20)

- Character identity exists as a locked written specification, but no approved final visual asset exists.
- Tiny-Voca Egyptian voice is audition-only; human review and commercial-use clearance are unresolved.
- Scene footage remains planned / candidate, not approved.
- Latest readiness workflow correctly blocked release: voice assembly, Remotion type-check, staging, render, and final artifact publication were skipped because approval gates were not met. The workflow ended in failure intentionally at the release gate; this is not a software build failure.
- Quality and preflight build workflows passed, but no finished MP4 is established.

## Reliability rules

- Keep source scripts, manifests, prompts, and render settings in Git.
- Keep large media assets in versioned artifact storage or local backup; do not commit huge generated binaries to Git.
- Use immutable asset IDs and SHA-256 hashes.
- Use one scene per resumable unit and cache successful renders.
- Every optional provider adapter must expose: availability, free-tier status, quota/error, output path, license metadata, and retry policy.
- If free quota or network is exhausted, queue the task for later or use the local fallback. Never switch to a paid tier.
- A human approval remains mandatory for character identity, voice quality/rights, and final release.
