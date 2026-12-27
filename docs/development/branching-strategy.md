# SCALE — Git Branching Strategy

## 1. Purpose

This document defines the Git branching and collaboration strategy used by SCALE.

The objective is to maintain stable production code, support parallel development, and ensure that every change passes the required engineering checks before merging.

## 2. Permanent Branches

### 2.1 main

Purpose:
- Represents the stable production-ready codebase.
- Contains reviewed and validated changes.
- Serves as the source for production releases.

Rules:
- Direct pushes are prohibited.
- Changes must enter through Pull Requests.
- Required CI checks must pass before merging.
- Only reviewed changes may be merged.

### 2.2 develop

Purpose:
- Integration branch for completed development work.
- Receives changes from feature and bug-fix branches.
- Provides a shared branch for integration testing.

Rules:
- Changes should enter through Pull Requests.
- CI checks should pass before merging.
- It may contain work that is not yet production-ready.

## 3. Supporting Branches

### 3.1 Feature Branches

Naming convention:

feature/<short-description>

Examples:
- feature/workload-profiler
- feature/benchmark-engine
- feature/resource-monitor
- feature/performance-analyzer

Purpose:
- Implement individual capabilities.
- Keep changes isolated from shared branches.

### 3.2 Bug-Fix Branches

Naming convention:

fix/<short-description>

Examples:
- fix/latency-calculation
- fix/config-validation

Purpose:
- Correct defects without mixing unrelated changes.

### 3.3 Documentation Branches

Naming convention:

docs/<short-description>

Examples:
- docs/system-architecture
- docs/api-reference

Purpose:
- Maintain project documentation independently when appropriate.

### 3.4 Release Branches

Naming convention:

release/<version>

Example:
- release/0.1.0

Purpose:
- Prepare and validate a release.
- Stabilize release-specific changes.
- Coordinate release documentation and versioning.

Release branches will be introduced when the release process requires them.

## 4. Standard Development Workflow

1. Start from the latest develop branch.
2. Create a feature, fix, or documentation branch.
3. Implement a focused change.
4. Add or update automated tests.
5. Run formatting, linting, and tests locally.
6. Push the branch to GitHub.
7. Open a Pull Request targeting develop.
8. Review the changes and CI results.
9. Merge after required checks and reviews pass.
10. Delete the temporary branch after merging when appropriate.

## 5. Production Promotion Workflow

The intended promotion path is:

feature/fix/docs
        |
        v
     develop
        |
        v
     release
        |
        v
       main
        |
        v
    Production

For the initial development phase, a release branch may be skipped when the release process does not require one.

## 6. Branch Naming Rules

- Use lowercase names.
- Separate words using hyphens.
- Keep names short and descriptive.
- Avoid spaces and special characters.
- Each branch should represent a focused unit of work.

## 7. Pull Request Requirements

Every Pull Request should include:

- A clear title.
- A description of the problem being solved.
- A summary of the implementation.
- Relevant tests.
- Any documentation updates.
- Known limitations or risks.

Before merging:

- CI checks must pass.
- Merge conflicts must be resolved.
- Required reviews must be completed.
- Changes must target the correct base branch.

## 8. Commit Message Convention

Use descriptive commit messages with conventional prefixes.

Examples:

- feat: add workload profiler
- fix: correct token latency calculation
- docs: document benchmark architecture
- test: add benchmark engine tests
- refactor: separate backend adapters
- chore: update development tooling

## 9. Branch Cleanup

Temporary feature and fix branches should be deleted after successful merging when they are no longer needed.

Permanent branches must not be deleted as part of routine cleanup.

## 10. Strategy Evolution

Branching rules may evolve as the project grows.

Any significant change to this strategy should be documented and reviewed before adoption.