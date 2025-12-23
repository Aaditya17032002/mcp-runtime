# Deployment Guide

Guide for building and publishing mcp-runtime to PyPI.

## Navigation

- **[← Main README](README.md)** - Overview and API reference
- **[Gemini Integration Guide →](GEMINI_INTEGRATION_GUIDE.md)** - Complete Gemini setup
- **[Customization Guide →](CUSTOMIZATION_GUIDE.md)** - Custom adapters and prompts
- **[Installation Guide →](INSTALL_TEST.md)** - Installation instructions
- **[Quick Answer →](QUICK_ANSWER.md)** - Understanding control and responsibilities

---

## Quick Links

| Topic | Link |
|-------|------|
| Main Documentation | [README.md](README.md) |
| Gemini Integration | [GEMINI_INTEGRATION_GUIDE.md](GEMINI_INTEGRATION_GUIDE.md) |
| Customization | [CUSTOMIZATION_GUIDE.md](CUSTOMIZATION_GUIDE.md) |
| Quick Reference | [QUICK_ANSWER.md](QUICK_ANSWER.md) |
| Installation | [INSTALL_TEST.md](INSTALL_TEST.md) |

## Production PyPI Upload

### Step 1: Build the Package
```bash
python -m build
```

### Step 2: Upload to Production PyPI
```bash
python -m twine upload dist/mcp_runtime-0.1.4*
```

When prompted:
- Username: `__token__`
- Password: `YOUR_PYPI_API_TOKEN` (Get your token from https://pypi.org/manage/account/token/)

### Step 3: Verify Installation
```bash
pip install mcp-runtime==0.1.4
```

## Author Information
- **Name:** Aditya Jangam
- **Email:** adjangam9@gmail.com
- **GitHub:** https://github.com/Aaditya17032002

