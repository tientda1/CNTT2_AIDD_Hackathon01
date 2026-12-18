# Project conventions

- Scope: LensHub backend, frontend, database, documentation, executable verification and Git/GitHub handoff.
- Git: preserve an original starter baseline, use meaningful commits, keep credentials/build outputs untracked and record actual log/diff/status evidence.
- Keep Java 17 / Spring Boot 3 and React / Vite. Use meaningful English identifiers.
- Keep LENSHUB_TODAY=2026-12-21; never expose .env credentials.
- Inclusive rental dates; only RESERVED and PICKED_UP hold a device.
- Return JSON errors {"error":"..."}: validation 400, missing rental 404, business conflict 409.
- Calculate integer VND with rounding; never hardcode sample IDs or amounts in business code.
- Save extension updates and history atomically using a transaction.
- Verify with real HTTP requests, persisted MySQL data and frontend build. Record actual outputs only.
- Preserve sample-agent.diff and the original sample data in database/init.sql.
