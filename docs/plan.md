# Implementation and verification plan

Prepared before implementation.

1. Fix inclusive date filtering, add category filter and pickup; verify real HTTP success and 400/404/409 boundaries.
2. Add extension entity/table, transactional service and history endpoint; verify tiered fees, count limit, overlap endpoints, invalid dates/states and persistence after restart.
3. Add return settlement and report; verify late tiers/cap, damage validation, early return decision, inclusive totals and invalid parameters.
4. Connect React filters/actions/history/report; build frontend and exercise UI.
5. Review the unchanged sample-agent.diff, record exactly three business defects with sample examples; write actual runtime results to submission.md.

6. Follow-up request: audit every exam criterion, repeat runtime verification, import the original ZIP as the first Git commit, separate documentation/backend/frontend/verification commits and publish the named GitHub repository. Record that Git history was created after implementation; do not backdate commits or imply otherwise.
