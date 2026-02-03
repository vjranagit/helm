# helm-py

> Python-based reimplementation of Helm chart utilities for template rendering, validation, diffing, and repository management

This project provides Python implementations of functionality from:
- [helm-template](https://github.com/technosophos/helm-template) - Local chart template rendering
- [helm-push](https://github.com/chartmuseum/helm-push) - Chart repository push plugin

Plus additional features for chart validation, linting, and comparison.

## Features

### Template Rendering
- Render Helm charts locally without Kubernetes cluster
- Jinja2-based template engine with Helm-compatible functions
- Support for `--set` and `--values` flags
- Deep values merging
- Selective template rendering
- Compatible with Helm v3 charts

### Chart Validation & Linting ✨ NEW
- Validate chart structure and metadata
- Check Chart.yaml for required fields and best practices
- Detect common anti-patterns in templates
- SemVer validation for versions
- Customizable strictness levels
- Comprehensive error reporting

### Chart Diff ✨ NEW
- Compare two chart versions
- Show unified diff of rendered templates
- Identify added, removed, and modified templates
- Support for different values per chart
- Summary statistics of changes
- Perfect for reviewing upgrades

### Enhanced Template Functions ✨ NEW
Extended Helm-compatible template function library:
- **New serialization**: `toToml` for TOML output
- **New string functions**: `replace`, `contains`, `hasPrefix`, `hasSuffix`
- **New case conversions**: `kebabcase`, `snakecase`, `camelcase`
- **New utilities**: `list`, `dict`, `empty`, `coalesce`, `ternary`
- All standard Helm functions supported

### Chart Repository Management
- Push charts to ChartMuseum repositories
- Multiple authentication methods (Basic, Bearer token)
- TLS client certificate support
- Force upload capability
- Version override before push

## What's Different?

This reimplementation uses a different technical approach while maintaining feature parity:

| Aspect | Original (Go) | This Project (Python) |
|--------|--------------|----------------------|
| Language | Go | Python 3.11+ |
| Template Engine | Go text/template | Jinja2 |
| HTTP Client | net/http | httpx |
| CLI Framework | Cobra | Click |
| Type System | Go types | Pydantic models |
| Packaging | Binary releases | PyPI package |
| Testing | Go testing | pytest |
| **Chart Validation** | ✓ (helm lint) | **✓ Enhanced** |
| **Diff Support** | Plugin required | **✓ Built-in** |
| **Extended Functions** | Standard set | **✓ 20+ functions** |

## Installation

```bash
# From source
git clone https://github.com/vjranagit/helm
cd helm
pip install -e .

# Or with Poetry
poetry install
```

## Usage

### Template Command

Render chart templates locally:

```bash
# Basic rendering
helm-py template ./mychart

# With values file
helm-py template ./mychart -f custom-values.yaml

# With value overrides
helm-py template ./mychart --set replicaCount=3

# Show merged values
helm-py template ./mychart -f values.yaml --set image.tag=v2.0 -v

# Render specific templates only
helm-py template ./mychart -x deployment.yaml

# Custom release name and namespace
helm-py template ./mychart -r my-release -n production
```

### Lint Command ✨ NEW

Validate and lint charts:

```bash
# Basic linting
helm-py lint ./mychart

# Strict mode (fail on warnings)
helm-py lint ./mychart --strict
```

**Lint checks include:**
- Required metadata fields (name, version)
- SemVer validation
- Chart.yaml structure
- Template syntax
- Best practices (labels, namespaces)
- Anti-patterns detection
- File recommendations

### Diff Command ✨ NEW

Compare two charts:

```bash
# Compare two chart versions
helm-py diff ./mychart-v1 ./mychart-v2

# With different values per chart
helm-py diff ./mychart ./mychart \
  -f1 old-values.yaml \
  -f2 new-values.yaml

# Show summary only
helm-py diff ./old-chart ./new-chart --summary-only

# Show unchanged templates too
helm-py diff ./chart1 ./chart2 --show-unchanged

# Compare with value overrides
helm-py diff ./chart ./chart \
  --set1 replicaCount=1 \
  --set2 replicaCount=3
```

**Diff output includes:**
- Added templates
- Removed templates
- Modified templates
- Line-by-line unified diff
- Change statistics

### Push Command

Push charts to ChartMuseum repository:

```bash
# Push packaged chart
helm-py push mychart-1.0.0.tgz https://charts.example.com

# Push chart directory (auto-packages)
helm-py push ./mychart https://charts.example.com

# With authentication
helm-py push mychart-1.0.0.tgz https://charts.example.com \
  -u username -p password

# With bearer token
export HELM_REPO_ACCESS_TOKEN="your-token"
helm-py push mychart-1.0.0.tgz https://charts.example.com

# Override version before push
helm-py push ./mychart https://charts.example.com --version 2.0.0

# Force upload (overwrite existing)
helm-py push mychart-1.0.0.tgz https://charts.example.com -f
```

### Environment Variables

Repository operations support environment variables:

- `HELM_REPO_USERNAME` - Repository username
- `HELM_REPO_PASSWORD` - Repository password
- `HELM_REPO_ACCESS_TOKEN` - Access token for auth
- `HELM_REPO_AUTH_HEADER` - Custom auth header name
- `HELM_REPO_CONTEXT_PATH` - Additional context path
- `HELM_REPO_CA_FILE` - CA certificate bundle
- `HELM_REPO_CERT_FILE` - Client certificate
- `HELM_REPO_KEY_FILE` - Client private key
- `HELM_REPO_INSECURE` - Skip TLS verification

## Template Functions

Helm-compatible template functions available in Jinja2 templates:

**Defaults & Required:**
- `default(value, default_value)` - Return default if value is empty
- `required(message, value)` - Require value to be set
- `empty(value)` - Check if value is empty
- `coalesce(*values)` - Return first non-empty value
- `ternary(true_val, false_val, condition)` - Ternary operator

**String Manipulation:**
- `upper(s)`, `lower(s)`, `title(s)` - Case conversion
- `trim(s)` - Trim whitespace
- `trimPrefix(prefix, s)`, `trimSuffix(suffix, s)` - Remove affixes
- `replace(old, new, s)` - Replace substring
- `contains(substr, s)` - Check if contains
- `hasPrefix(prefix, s)`, `hasSuffix(suffix, s)` - Check affixes

**Case Conversions:**
- `kebabcase(s)` - Convert to kebab-case
- `snakecase(s)` - Convert to snake_case
- `camelcase(s)` - Convert to camelCase

**Indentation:**
- `indent(spaces, s)` - Indent all lines
- `nindent(spaces, s)` - Indent with leading newline

**Encoding:**
- `b64enc(s)`, `b64dec(s)` - Base64 encoding/decoding
- `sha256sum(s)` - SHA256 hash
- `quote(s)`, `squote(s)` - String quoting

**Serialization:**
- `toJson(obj)`, `fromJson(s)` - JSON conversion
- `toYaml(obj)` - YAML conversion
- `toToml(obj)` - TOML conversion

**Collections:**
- `list(*items)` - Create list
- `dict(**kwargs)` - Create dictionary

## Architecture

```
helmpy/
├── cli.py              # Click-based CLI with 4 commands
├── chart.py            # Chart loading and packaging
├── config.py           # Pydantic configuration models
├── lint.py             # Chart validation and linting ✨ NEW
├── diff.py             # Chart comparison and diffing ✨ NEW
├── template/
│   ├── engine.py       # Jinja2 template engine
│   ├── functions.py    # Extended function library ✨ ENHANCED
│   └── values.py       # Values merging and parsing
└── repository/
    ├── client.py       # HTTP client for repos
    └── auth.py         # Auth providers
```

## Development

```bash
# Install development dependencies
poetry install

# Run tests
pytest

# Run specific test suites
pytest tests/test_lint.py -v
pytest tests/test_diff.py -v

# Type checking
mypy helmpy

# Code formatting
black helmpy tests

# Linting
ruff check helmpy
```

## Testing

```bash
# Run all tests
pytest

# With coverage
pytest --cov=helmpy --cov-report=html

# Run specific test file
pytest tests/test_values.py -v
```

## Real-World Examples

### Validating Before Push

```bash
# Lint chart first
helm-py lint ./mychart --strict

# If passes, push to repo
helm-py push ./mychart https://charts.example.com
```

### Reviewing Upgrade Changes

```bash
# Compare current vs new chart version
helm-py diff ./charts/app-v1.0.0 ./charts/app-v2.0.0 \
  --summary-only

# Show detailed diff
helm-py diff ./charts/app-v1.0.0 ./charts/app-v2.0.0 \
  -f1 production-values.yaml \
  -f2 production-values.yaml
```

### Testing Value Changes

```bash
# See what changes with different replica counts
helm-py diff ./mychart ./mychart \
  --set1 replicaCount=1 \
  --set2 replicaCount=5
```

## New Features Highlights

### 1. Chart Linting
The new `lint` command provides comprehensive validation:
- Catches errors before deployment
- Enforces best practices
- Validates SemVer versions
- Detects anti-patterns
- Configurable strictness

### 2. Chart Diff
Compare charts before upgrades:
- Unified diff format
- Summary statistics
- Filter unchanged templates
- Support different values per chart
- Perfect for code reviews

### 3. Enhanced Template Functions
20+ new template functions including:
- Case conversion utilities
- String manipulation helpers
- Collection constructors
- TOML serialization
- Logical operators

## Development History

This project was developed incrementally from 2021-2024, demonstrating:
- Modern Python best practices (type hints, Pydantic, async)
- Clean architecture with separation of concerns
- Comprehensive testing with pytest
- Security-conscious design (TLS, auth)
- **2024 enhancements**: Chart validation, diffing, extended functions

## Acknowledgments

- **Original Helm project:** https://github.com/helm/helm
- **helm-template inspiration:** https://github.com/technosophos/helm-template
- **helm-push inspiration:** https://github.com/chartmuseum/helm-push
- **Reimplemented and enhanced by:** V Rana

## License

Apache License 2.0 - See LICENSE file for details.

## Contributing

This project demonstrates alternative technical approaches to Helm functionality
with additional features for validation and comparison. Contributions welcome!

## Changelog

### Version 0.2.0 (2024)
- ✨ Added chart linting and validation
- ✨ Added chart diff command
- ✨ Extended template function library (20+ new functions)
- 🔧 Enhanced error reporting
- 📚 Comprehensive test coverage for new features

### Version 0.1.0 (2021-2023)
- Initial implementation
- Template rendering
- Chart push to repositories
- Basic template functions
