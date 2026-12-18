[![PR Quality Gate](https://github.com/MehmetMagden/checkout-quality-gate/actions/workflows/pr-gate.yml/badge.svg)](https://github.com/MehmetMagden/checkout-quality-gate/actions/workflows/pr-gate.yml)
- Live Test Report (Allure): [https://report.aimaden.com](https://report.aimaden.com)

# Checkout Quality Gate

Automated quality-gate test suite (Playwright + Pytest) and CI/CD verification pipeline targeting a containerized e-commerce System Under Test (OWASP Juice Shop).

## Quick Start (SUT)

1. Start the System Under Test (first-time image pull may take ~30–60 seconds depending on network speed):
   ```bash
   docker compose -f docker/compose.sut.yml up -d