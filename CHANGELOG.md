# Changelog

All notable changes to **Varizbin Python SDK** are documented in this file.
This project follows [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Removed
- Standardized on `VarizbinClient` and `X-Varizbin-*` webhook headers only (no legacy aliases or alternate headers).

### Added
- Added `CHANGELOG.md` and GitHub Issue / Pull Request templates (`.github/ISSUE_TEMPLATE/` and `.github/pull_request_template.md`).
- Cross-linked all 5 official Varizbin SDK repositories (`php`, `node`, `python`, `go`, `csharp`) in `README.md` and `README.fa.md`.

## [1.0.0] - 2026-12-28

### Added
- Initial zero-dependency official SDK release for [Varizbin](https://varizbin.ir) card-to-card payment verification.
- HMAC-SHA256 request signing with mandatory `X-Nonce` and `X-Content-SHA256` on receipt uploads.
- Order lifecycle helpers: create, get, claim (with receipt upload), cancel, and test-mode simulate pay.
- Webhook signature verification (`X-Varizbin-Timestamp` / `X-Varizbin-Signature`) with constant-time comparison and replay-window check.
- Telegram & Bale bot example, signed webhook receiver example, offline unit tests, and GitHub Actions CI.
