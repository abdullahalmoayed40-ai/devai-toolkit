# DevAI Toolkit

Local-first developer assistance for code review, test planning and documentation.
Prepare focused AI prompts from explicitly selected source files or staged Git
changes. Preview locally by default, or opt in to a hosted model for suggestions.

**Status:** early-stage, experimental v0.1.0. Feedback and reproducible bug
reports are welcome. No adoption or endorsement is implied.

## Requirements

- Python 3.10 or newer; no third-party runtime dependencies.
- Git for staged-diff mode only.
- Optional: an OpenAI API key with access to a suitable model and API billing.

## Quick start

Clone this repository and change into its directory. Use the absolute path to
`devai.py` if running inside another project.

```sh
python3 devai.py --version
python3 devai.py review --file devai.py
python3 devai.py tests --file devai.py
python3 devai.py docs --file devai.py
```

Use `--file` multiple times to include related source files. In another Git
project, stage the changes you intend to review and run:

```sh
python3 /path/to/devai-toolkit/devai.py review --staged
```

Only staged changes are included; untracked files and unstaged changes are not.
Deleted lines may still contain sensitive data. Always inspect the preview.

## Optional AI mode

The same commands can call the OpenAI Responses API if you explicitly add
`--send`. Configure your key in the **OPENAI_API_KEY** environment variable
through your shell's secure secret-management mechanism. Never commit it.
Then configure an available model ID using `OPENAI_MODEL` or pass it with
`--model`.

```sh
python3 devai.py review --file devai.py --send --model YOUR_MODEL_ID
```

This sends the exact selected data and task instructions to OpenAI's API. It
may incur API charges and is subject to the provider's data handling policies.
The request sets `store: false`, which is not a guarantee of zero retention.
The project does not need an API key for local preview mode.

See the [Responses API documentation](https://developers.openai.com/api/reference/resources/responses/methods/create).

## Privacy and limitations

- No network request happens without `--send`.
- Files must be UTF-8 text inside the current working directory.
- Common sensitive paths and credential-like patterns are blocked. This is a
  best-effort safeguard, **not** comprehensive secret scanning. Review the
  exact preview before sending anything; do not submit proprietary or
  personal data without authorization.
- Context is limited to 100,000 UTF-8 bytes. Select less code if the limit is
  exceeded. Very large Git diffs are not recommended.
- Model output is advisory and can be wrong. The tool never executes generated
  commands, edits source code, or commits changes.
- The API path has unit tests using mock responses; live API access requires
  your credentials and is not part of the offline test suite.

## Development

```sh
python3 -m unittest discover -s tests -v
```

See [CONTRIBUTING.md](CONTRIBUTING.md) for development and review guidelines
and [SECURITY.md](SECURITY.md) for safe reporting instructions.

## License

MIT — see [LICENSE](LICENSE).
