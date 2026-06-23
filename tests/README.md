# Tests

The repository currently includes a small unit-test module focused on encoding and dictionary behavior:

- `tests/test_encoding.py`

Run it with:

```bash
python -m unittest tests.test_encoding
```

The current coverage is intentionally lightweight and focuses on:

- text-to-Morse conversion;
- Morse-to-text decoding;
- gesture-sequence to Morse conversion;
- gesture code mapping;
- dictionary consistency checks.
