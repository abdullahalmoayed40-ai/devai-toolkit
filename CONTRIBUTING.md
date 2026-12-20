# Contributing

Thank you for considering a contribution.

1. Open an issue describing the problem, a minimal reproduction and expected
   behavior. Never include secrets or private code.
2. Fork the repository and make a focused change.
3. Add tests for new behavior and regressions. Run
   `python3 -m unittest discover -s tests -v`.
4. Open a pull request describing the change, tests run, and any privacy impact.

Keep dependencies minimal and network actions opt-in. Never add functionality
that executes model output without explicit user approval. Prefer clear error
messages over silent failure.

Maintainer reviews should check reproducibility, correctness, privacy and tests.
This project is early-stage; response times are not guaranteed.
