.PHONY: help doctor guard-test preflight agent bootstrap

help:            ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN{FS=":.*?## "};{printf "  %-12s %s\n",$$1,$$2}'

doctor:          ## Lint the context tree for anti-patterns
	@python3 scripts/doctor.py

doctor-strict:   ## Same, but warnings fail (use this in CI)
	@python3 scripts/doctor.py --strict

guard-test:      ## Assert the PreToolUse guard blocks what it must
	@bash .claude/hooks/guard-selftest.sh

preflight:       ## What SessionStart reports
	@bash .claude/hooks/preflight.sh

agent:           ## Scaffold an isolated agent workspace: make agent NAME=alpha
	@bash scripts/scaffold-agent.sh $(NAME)

check:           ## doctor + guard-test
	@python3 scripts/doctor.py && bash .claude/hooks/guard-selftest.sh
