# Beyond the Frame — Automation Operating Plan

## Objective
Operate the production pipeline for the serialized YouTube channel with the lowest practical manual workload while preserving media quality, character continuity, licensing, and release integrity.

## Control plane
- GitHub repository and the `beyond-the-frame` branch are the source of truth for scripts, manifests, prompts, code, QA and release state.
- GitHub Actions is the default execution engine because it is versioned with the project, auditable, and can run on a schedule without a separate hosted automation account.
- Remotion assembles approved footage, narration, subtitles and sound design. FFmpeg/ffprobe validate the rendered media.
- n8n or Make are optional adapters, not the production source of truth. Add one only when a concrete external integration is required and credentials are available. Do not duplicate GitHub Actions jobs in a second orchestrator.

## Pipeline stages
1. Story package: screenplay, scene timing, shot list, dialogue script, Arabic and English metadata.
2. Asset generation: create candidate character/scene assets from the locked character bible and shot prompts.
3. Asset verification: record file hashes, dimensions, durations, provenance and license evidence. Candidate assets remain unapproved.
4. Voice: generate Egyptian Arabic line takes; probe exact durations; assemble dialogue-aligned subtitles from measured timings, not guessed timings.
5. Editorial: assemble scene clips, narration, ambience, music/SFX and bilingual subtitles in Remotion.
6. QA: JSON/schema checks, TypeScript checks, full decode, duration, frame rate, dimensions, audio presence, subtitle coverage, continuity and loudness checks.
7. Release: upload a validated artifact; prepare title, description, thumbnail and chapters. Publishing requires configured YouTube OAuth/API credentials and an explicit release authorization until a safe publishing policy is configured.

## Required release gates
- Canonical Explorer character reference is approved and hash-bound.
- Every scene clip is present, decodable, and approved; no placeholder media.
- Voice is reviewed and its model, dataset and output rights are evidenced for the intended use.
- Arabic and English dialogue subtitles are reviewed and hash-bound.
- Final MP4 passes full media validation.
- Metadata and thumbnail are present.
- No credential or permission failure is bypassed.

## Current verified state (2026-12-19)
- The latest workflow run on branch `beyond-the-frame` (run 50534728634, commit `b48fc53e582311fe97e9a3ebfed911d8fdd35a68`) completed its manifest and readiness checks.
- Remotion install, type-check, footage staging, voice assembly, render, media validation and artifact publication were skipped because the teaser readiness gate was false.
- The latest code/manifest quality workflow (run 50534728621, same commit) completed successfully.
- The main episode remains preproduction: the canonical character, approved scene footage, approved/rights-cleared voice, reviewed dialogue subtitles and final mix are not yet release-ready.
- A successful CI workflow is not evidence that a video was rendered.

## Automation policy
- Run scheduled code/manifest QA and production readiness checks through GitHub Actions.
- Review workflow failures and update this status document with verified run IDs, exact blockers and next machine-actionable steps.
- Never invent asset approvals, reviewer identities, licenses, hashes, or completed renders.
- Never publish to YouTube unless the channel integration is configured, the exact video passed validation, and the release authorization policy is satisfied.
- Do not use paid generation credits or paid APIs without explicit approval.
- Prefer deterministic open-source tooling and cache dependencies where possible.

## External orchestration decision
Do not add Make or n8n yet. No concrete external service credentials or channel connection are confirmed, and the current pipeline can be orchestrated within GitHub Actions. Revisit n8n only for cross-service event routing (for example, a connected YouTube channel, Telegram notifications, or a managed asset store) after those integrations are actually available. This avoids an unnecessary second failure surface.
