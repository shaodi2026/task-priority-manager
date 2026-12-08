# Changelog

All notable changes to this project are documented here.
The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and versions follow [Semantic Versioning](https://semver.org/).

## [0.1.0] - 2026-12-09

### Added
- Task model with importance (1–5), due date, effort estimate, dependencies and status.
- Eisenhower four-quadrant classification (configurable importance/urgency thresholds).
- Deadline urgency scoring (0–100, overdue capped at 100 with separate overdue-age signal) and combined priority ranking with deterministic tie-breakers.
- Dependency handling: executability checks, blocked-task reporting, topological sort (Kahn) and cycle detection with the offending cycle path.
- Daily plan generation that schedules executable tasks by priority within an available-minutes budget, with deferred/blocked reporting and per-quadrant focus minutes.
- Completion statistics: overall rate, per-quadrant breakdown, completions per day, overdue rate.
- Import/export: dict records, JSON and CSV.
- Test suite (unittest) including randomised oracle cross-checks for ranking, topological ordering and statistics.
- Runnable workplace demo in `examples/demo.py`.
