# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.2.0] - 2026-12-10

### Added
- Add tenant app install, risk model and component finding models
- Add fields and filters new in Snyk API 2026-09-09

### Changed
- Default to Snyk REST API version 2026-09-09
- Update Snyk REST API spec to version 2026-09-09
- Drop unused dacite and parametrize reference tests

### Fixed
- Send model filters under the spec's query parameter names in [#5](https://github.com/clearskies-py/snyk/pull/5)
- Send relationships only where the PATCH schema needs it in [#4](https://github.com/clearskies-py/snyk/pull/4)
- Fix REST updates, counting and header overrides
- Paginate only v1 endpoints that support it in [#3](https://github.com/clearskies-py/snyk/pull/3)
- Make v1 writes, updates and pagination match the API
- Let SnykTenantMembership change a member's role in [#2](https://github.com/clearskies-py/snyk/pull/2)
- Cover membership role update with an empty 204 response
- Send org relationships when creating org memberships
- Assert reference models resolve to the exported class in [#1](https://github.com/clearskies-py/snyk/pull/1)

## [2.1.2] - 2026-12-09

### Changed
- Bump version to v2.1.2 by @github-actions[bot]
- Update dependencies

### Fixed
- Return empty list for responses without data

## [2.1.1] - 2026-10-20

### Changed
- Bump version to v2.1.1 by @github-actions[bot]
- Update dependencies and require certifi 2026.10.19

### Fixed
- Silence new ty override errors

## [2.1.0] - 2026-09-24

### Added
- Add missing relationships for nested Snyk endpoints
- Add BelongsTo/HasMany relationships across all models

### Changed
- Bump version to v2.1.0 by @github-actions[bot]
- Fill JSON:API relationship data into models like the v1 module
- Update to latest version 0.0.51
- Use adapter style for the backends

### Fixed
- Fill email, name and username on SnykGroupMember and SnykOrgMember
- Stop v1 pagination on an empty page

### Removed
- Remove unusable SnykProject.fix_pull_requests relationship
- Remove mypy dev dependency

## [2.0.17] - 2026-08-31

### Changed
- Bump version to v2.0.17 by @github-actions[bot]

### Fixed
- Only add count=true for list queries on SnykTarget

## [2.0.16] - 2026-08-31

### Changed
- Bump version to v2.0.16 by @github-actions[bot]

### Fixed
- Enable counting and fix boolean query param serialisation

## [2.0.15] - 2026-08-31

### Added
- Add reverse check for spec query params missing from models
- Add count support via meta.count in API responses

### Changed
- Bump version to v2.0.15 by @github-actions[bot]

### Fixed
- Resolve missing spec query param columns and harden compliance tool

## [2.0.14] - 2026-08-27

### Added
- Add missing fields and search parameters to all 65 Snyk models for v2 REST API spec compliance

### Changed
- Bump version to v2.0.14 by @github-actions[bot]
- Update spec files with latest version

## [2.0.13] - 2026-07-01

### Added
- Add context backend test

### Changed
- Bump version to v2.0.13 by @github-actions[bot]
- Update dependencies

### Fixed
- Fix typing issues

## [2.0.12] - 2026-03-03

### Changed
- Bump version to v2.0.12 by @github-actions[bot]

### Fixed
- Routing data

## [2.0.11] - 2026-03-03

### Changed
- Bump version to v2.0.11 by @github-actions[bot]

### Fixed
- Routing data

## [2.0.10] - 2026-02-26

### Changed
- Bump version to v2.0.10 by @github-actions[bot]
- Select list column

## [2.0.9] - 2026-02-23

### Added
- Add dataclass for import logs

### Changed
- Bump version to v2.0.9 by @github-actions[bot]

## [2.0.8] - 2026-02-23

### Changed
- Bump version to v2.0.8 by @github-actions[bot]

### Fixed
- Set correct headers

## [2.0.7] - 2026-02-23

### Changed
- Bump version to v2.0.7 by @github-actions[bot]

### Fixed
- Set correct headers

## [2.0.6] - 2026-02-19

### Changed
- Bump version to v2.0.6 by @github-actions[bot]

### Fixed
- Update / create map request data

## [2.0.5] - 2026-02-18

### Changed
- Bump version to v2.0.5 by @github-actions[bot]
- Update lock file

### Fixed
- Set job id

## [2.0.4] - 2026-02-17

### Added
- Add backend for the import jobs to handle the location header

### Changed
- Bump version to v2.0.4 by @github-actions[bot]

## [2.0.3] - 2026-02-17

### Changed
- Bump version to v2.0.3 by @github-actions[bot]
- Update all docstrings examples
- Update configs.json

### Fixed
- Sbom-test class exclude due build configurtion

## [2.0.2] - 2026-02-16

### Added
- Add snyk import project models

### Changed
- Bump version to v2.0.2 by @github-actions[bot]

### Fixed
- Fix uneeded pyproject.toml for doc

## [2.0.1] - 2026-02-10

### Added
- Add flags for delete, create, update, query

### Changed
- Bump version to v2.0.1 by @github-actions[bot]
- Linting
- Update readme
- Setup the snyk module

### Removed
- Remove circular dependency injenction

## New Contributors
* @github-actions[bot] made their first contribution
* @ made their first contribution
[2.2.0]: https://github.com/clearskies-py/snyk/compare/v2.1.2..v2.2.0
[2.1.2]: https://github.com/clearskies-py/snyk/compare/v2.1.1..v2.1.2
[2.1.1]: https://github.com/clearskies-py/snyk/compare/v2.1.0..v2.1.1
[2.1.0]: https://github.com/clearskies-py/snyk/compare/v2.0.17..v2.1.0
[2.0.17]: https://github.com/clearskies-py/snyk/compare/v2.0.16..v2.0.17
[2.0.16]: https://github.com/clearskies-py/snyk/compare/v2.0.15..v2.0.16
[2.0.15]: https://github.com/clearskies-py/snyk/compare/v2.0.14..v2.0.15
[2.0.14]: https://github.com/clearskies-py/snyk/compare/v2.0.13..v2.0.14
[2.0.13]: https://github.com/clearskies-py/snyk/compare/v2.0.12..v2.0.13
[2.0.12]: https://github.com/clearskies-py/snyk/compare/v2.0.11..v2.0.12
[2.0.11]: https://github.com/clearskies-py/snyk/compare/v2.0.10..v2.0.11
[2.0.10]: https://github.com/clearskies-py/snyk/compare/v2.0.9..v2.0.10
[2.0.9]: https://github.com/clearskies-py/snyk/compare/v2.0.8..v2.0.9
[2.0.8]: https://github.com/clearskies-py/snyk/compare/v2.0.7..v2.0.8
[2.0.7]: https://github.com/clearskies-py/snyk/compare/v2.0.6..v2.0.7
[2.0.6]: https://github.com/clearskies-py/snyk/compare/v2.0.5..v2.0.6
[2.0.5]: https://github.com/clearskies-py/snyk/compare/v2.0.4..v2.0.5
[2.0.4]: https://github.com/clearskies-py/snyk/compare/v2.0.3..v2.0.4
[2.0.3]: https://github.com/clearskies-py/snyk/compare/v2.0.2..v2.0.3
[2.0.2]: https://github.com/clearskies-py/snyk/compare/v2.0.1..v2.0.2

<!-- generated by git-cliff -->
