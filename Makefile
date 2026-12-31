SHELL := /bin/bash

.PHONY: test test-foreground test-rest check check-rest check-syntax check-static strict-check review-workspace-preflight-test qualify-opencode-profile-test qualify-opencode-profile qualify-opencode-tools-test qualify-opencode-tools

# Hosted partitions have separate checkouts; local suites share one checkout.
.NOTPARALLEL: test

test: test-foreground test-rest

test-foreground: check-syntax
	python3 -I -B .agents/skills/workspace-orchestrator/tests/foreground-handoff-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/foreground-delivery-test.py

test-rest: check-syntax
	python3 -I -B tests/ci-tool-installer-test.py
	python3 -I -B tests/ci-partition-test.py
	python3 -I -B tests/syntax-first-test.py
	python3 -I -B tests/core-quality-check-test.py
	python3 -I -B tests/strict-progress-test.py
	python3 -I -B tests/cooperative-session-binding-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/dual-format-core-test.py
	python3 -I -B tests/dual-format-integration-test.py
	python3 -I -B tests/portable-work-contract-test.py
	python3 -I -B tests/capacity-linux-parser-test.py
	python3 -I -B tests/package-inventory-test.py
	python3 -I -B tests/check-packaging-test.py
	python3 -I -B scripts/check-packaging.py
	python3 -I -B tests/workflow-outcomes-test.py
	python3 -I -B tests/release-config-test.py
	python3 -I -B tests/shared-authority-admission-test.py
	python3 -I -B tests/workspace-cleanup-test.py
	python3 -I -B .agents/skills/federal-authority-research/tests/validate-test.py
	python3 -I -B tests/pr-review-eligibility-test.py
	python3 -I -B tests/pr-description-guidance-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/runtime-observation-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/native-process-observation-test.py
	python3 -I -B tests/scoped-autonomy-contract-test.py
	python3 -I -B tests/task-store-inventory-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/review-reservation-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/review-handoff-test.py
	python3 -I -B tests/review-workspace-preflight-test.py
	python3 -I -B tests/qualify-opencode-profile-test.py
	python3 -I -B tests/qualify-opencode-tools-test.py
	python3 -I -B tests/delivery-batch-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/candidate-binding-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/monitor-journal-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/qualification-driver-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/repair-proposal-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/repair-apply-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/execution-plan-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/execution-observe-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/review-packet-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/review-evidence-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/review-run-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/review-collect-test.py
	python3 -I -B .agents/skills/workspace-orchestrator/tests/review-accept-test.py
	PYTHONDONTWRITEBYTECODE=1 bash .agents/skills/cross-repo-epic/tests/portfolio-status-test.sh
	PYTHONDONTWRITEBYTECODE=1 bash .agents/skills/cross-repo-epic/tests/epic-status-test.sh
	PYTHONDONTWRITEBYTECODE=1 bash .agents/skills/workspace-orchestrator/tests/orchestrator-state-test.sh
	PYTHONDONTWRITEBYTECODE=1 bash .agents/skills/workspace-orchestrator/tests/orchestrator-monitor-test.sh
	PYTHONDONTWRITEBYTECODE=1 bash .agents/skills/workspace-orchestrator/tests/orchestrator-demo.sh
	PYTHONDONTWRITEBYTECODE=1 bash .agents/skills/workspace-orchestrator/tests/orchestrator-production-worktree-test.sh
	bash tests/import-sync-test.sh
	bash tests/opencode-compat-test.sh
	bash tests/forbidden-paths-test.sh
	bash tests/strict-version-test.sh
	bash tests/evaluate-workflow-test.sh
	bash tests/cohort-reflection-test.sh
	python3 -I -B tests/append-cohort-event-test.py
	python3 -I -B tests/intake-inventory-test.py
	python3 -I -B tests/merge-evidence-test.py
	python3 -I -B tests/observe-merge-test.py
	python3 -I -B tests/plan-exception-test.py
	python3 -I -B tests/evaluate-exception-replay-test.py
	python3 -I -B tests/check-intake-sources-test.py
	python3 -I -B tests/observe-github-issues-test.py
	python3 -I -B tests/observe-review-requests-test.py
	python3 -I -B tests/adapt-issues-capture-test.py
	python3 -I -B tests/check-native-ownership-test.py
	python3 -I -B tests/native-claim-test.py
	python3 -I -B tests/prepare-task-claim-test.py
	python3 -I -B tests/prepare-approved-claim-test.py
	python3 -I -B tests/journal-claim-intent-test.py
	python3 -I -B tests/journal-approved-claim-test.py
	python3 -I -B tests/publish-github-assignment-test.py
	python3 -I -B tests/assignment-dispatch-test.py
	python3 -I -B tests/standing-grant-test.py
	python3 -I -B tests/standing-grant-executor-test.py
	python3 -I -B tests/observe-github-claims-test.py
	python3 -I -B tests/observe-claim-intent-test.py
	python3 -I -B tests/record-claim-observation-test.py
	bash tests/operating-surface-test.sh

review-workspace-preflight-test:
	sh -n scripts/review-workspace-preflight.sh
	python3 -I -B tests/review-workspace-preflight-test.py

qualify-opencode-profile-test:
	python3 -I -B tests/qualify-opencode-profile-test.py

# Guest-only: caller supplies --isolated-guest and all binary/output bindings.
qualify-opencode-profile:
	python3 -I -B scripts/qualify-opencode-profile.py $(QUALIFY_ARGS)

qualify-opencode-tools-test:
	python3 -I -B tests/qualify-opencode-tools-test.py

# Opt-in actual binary dispatch. Run ONLY in an independently isolated guest.
qualify-opencode-tools:
	python3 -I -B scripts/qualify-opencode-tools.py $(QUALIFY_TOOLS_ARGS)

check: test
	@$(MAKE) --no-print-directory check-static

check-rest: test-rest
	@$(MAKE) --no-print-directory check-static

# Shared prerequisite: finish cheap syntax checks before either test partition.
check-syntax:
	sh -n scripts/review-workspace-preflight.sh
	@set -euo pipefail; while IFS= read -r file; do bash -n "$$file"; done < <(git ls-files --cached --others --exclude-standard -- '*.sh' '.agents/skills/*/tests/fixtures/*/gh')
	@PYTHONDONTWRITEBYTECODE=1 python3 -c 'import ast, pathlib, subprocess; files = [pathlib.Path(p) for p in subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.py"], text=True).splitlines()]; [compile(ast.parse(p.read_text(encoding="utf-8"), filename=str(p)), str(p), "exec") for p in files]; print(f"python syntax: PASS ({len(files)} files)")'
	@PYTHONDONTWRITEBYTECODE=1 python3 -c 'import json, pathlib, subprocess; files = [pathlib.Path(p) for p in subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard", "--", "*.json"], text=True).splitlines()]; [json.loads(p.read_text(encoding="utf-8")) for p in files]; print(f"json syntax: PASS ({len(files)} files)")'

# Run after the selected tests, including when the caller uses parallel make.
check-static:
	@set -euo pipefail; tmp="$$(mktemp)"; (cd .agents/skills/workspace-orchestrator && find . -type d -name __pycache__ -prune -o -type f ! -name CANONICAL-SHA256SUMS ! -name '*.pyc' ! -name '*.pyo' -print0 | LC_ALL=C sort -z | xargs -0 shasum -a 256) > "$$tmp"; diff -u .agents/skills/workspace-orchestrator/CANONICAL-SHA256SUMS "$$tmp"; rm -f "$$tmp"
	@if command -v shellcheck >/dev/null 2>&1; then git ls-files -z --cached --others --exclude-standard -- '*.sh' '.agents/skills/*/tests/fixtures/*/gh' | xargs -0 shellcheck && printf '%s\n' 'shellcheck: PASS'; else printf '%s\n' 'shellcheck: SKIP (not installed)'; fi
	@bash scripts/forbidden-paths.sh --check
	@set -euo pipefail; pattern='-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,}|AKIA[0-9A-Z]{16}'; while IFS= read -r file; do if grep -Iq . "$$file" && grep -En -- "$$pattern" "$$file"; then exit 1; fi; done < <(git ls-files --cached --others --exclude-standard)
	@printf '%s\n' 'repository checks: PASS'

strict-check: ## Run all pinned local quality/security gates
	@bash scripts/strict-check.sh

core-quality-check: ## Run the quality subset also enforced by hosted CI
	@bash scripts/core-quality-check.sh
