# Contributing to MEGAN

We welcome contributions to the MEGAN Medical AI platform! This document provides guidelines for contributing.

## Code of Conduct

- Be respectful and professional
- Focus on medical accuracy and patient safety
- Maintain HIPAA/GDPR compliance in all contributions
- Document all medical assumptions and limitations

## How to Contribute

### Reporting Bugs

1. Check if the bug has already been reported
2. Use the bug report template
3. Include:
   - Clear description
   - Steps to reproduce
   - Expected vs actual behavior
   - System information
   - Logs (with PHI removed)

### Suggesting Features

1. Check existing feature requests
2. Describe the medical use case
3. Explain expected benefits
4. Consider compliance implications

### Pull Requests

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Make your changes
4. Add tests
5. Update documentation
6. Commit with clear messages
7. Push to your branch
8. Open a Pull Request

### Code Standards

- Follow PEP 8 style guide
- Add type hints
- Write comprehensive docstrings
- Include unit tests
- Ensure HIPAA compliance

### Medical AI Standards

- Cite medical sources
- Include clinical validation
- Document limitations
- Add appropriate disclaimers
- Test for bias

### Testing

```bash
# Run unit tests
pytest tests/

# Run with coverage
pytest --cov=src tests/

# Run specific test
pytest tests/test_models.py
```

### Documentation

- Update README for user-facing changes
- Add docstrings for all functions
- Update API documentation
- Include usage examples

## Development Setup

```bash
# Clone repository
git clone <repository-url>
cd offc\ work

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Run tests
pytest
```

## Medical Review Process

All medical-related changes must:
1. Be reviewed by a medical professional
2. Include clinical validation results
3. Cite relevant medical literature
4. Pass safety checks

## Questions?

- Open an issue
- Contact: dev@megan.health
- Join our Discord community

Thank you for contributing to advancing medical AI! 🏥
