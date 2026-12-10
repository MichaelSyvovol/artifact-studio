# artifact-studio

Build styled, bilingual Claude artifacts for documents such as setup guides and agent guides, with a downloadable kit, swappable visual styles and browser checks before publishing.

## Install

```
claude plugin marketplace add <path-or-owner/repo>
claude plugin install artifact-studio@artifact-studio-local
```

## Requirements

- Python 3.10 or newer (standard library only).

## Development

```
pip install -r requirements-dev.txt
python -m pytest tests -q
```
