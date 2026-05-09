# Projects Folder Reorganization Plan

## Goal
Organize `Projects/` root so it contains only shared/general resources, with `shared/`, `projects/`, `docs/`, `api-contracts/` as dedicated top-level directories.

## Checklist

### Phase 1: Document & Contract Files
- [ ] Move `api-contract-2.1.0.0.0.0.0.0.md` → `api-contracts/v2.1.0.0.0.0.0.0.md`
- [ ] Move `api-contracts.0.1.0.0.1.0.0.md` → `api-contracts/v1.0.0.0.0.0.0.0.md`
- [ ] Move `bug-contracts-001.0.0.0.0.0.0.md` → `docs/bug-001.0.0.0.0.0.0.md`
- [ ] Rename `api-contracts/v2.1.0.0.0.0.0.0.md` → `api-contracts/v2.1.0.md`
- [ ] Rename `api-contracts/v1.0.0.0.0.0.0.0.md` → `api-contracts/v1.0.0.md`
- [ ] Rename `docs/bug-001.0.0.0.0.0.0.md` → `docs/bug-report-001.0.0.0.0.0.0.md`

### Phase 2: Move Shared Agents
- [ ] Move `backend/` → `shared/backend/`
- [ ] Move `frontend/` → `shared/frontend/`
- [ ] Move `qa/` → `shared/qa/`

### Phase 3: Consolidate Projects
- [ ] Move `ZZ-contracts_personal_finance_app/` → `projects/personal-finance-contracts-app/backend/`
- [ ] Move `ZZ-personal-finance-contracts-app-frontend/` → `projects/personal-finance-contracts-app/frontend/`
- [ ] Rename `projects/personal-finance-contracts-app/backend/ZZ-personal-finance-contracts-app/` → `projects/personal-finance-contracts-app/backend/`
- [ ] Delete empty `ZZ-*` folders after consolidation
- [ ] Create `projects/personal-finance-contracts-app/CLAUDE.0.0.0.0.0.0.0.md` (orchestrator for this project)

### Phase 4: Cleanup
- [ ] Update `CLAUDE.0.0.0.0.0.0.0.md` at root to reflect new structure
- [ ] Verify all files are in correct locations
- [ ] Test that orchestrator can dispatch agents to correct paths