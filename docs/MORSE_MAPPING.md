# Morse Mapping Review

## Purpose

This document records the status of the Morse mapping used by the current repository.

## Important Note

The project currently uses a Morse dictionary that is internally reused across encoding and decoding, so the application can still operate consistently within its own pipeline.

However, several entries do **not** match standard Morse code.

## Detected Non-Standard Entries

| Symbol | Current Value | Standard Value |
|---|---|---|
| `A` | `...-` | `.-` |
| `G` | `-.-.-` | `--.` |
| `J` | `.-.-.-` | `.---` |
| `K` | `.-.-` | `-.-` |
| `M` | `-.-` | `--` |
| `O` | `-..-.-` | `---` |
| `P` | `.-..-.` | `.--.` |
| `Q` | `-...-.-` | `--.-` |
| `V` | `.-` | `...-` |
| `W` | `.-..-` | `.--` |
| `Y` | `-.-..-` | `-.--` |
| `Z` | `-.-..` | `--..` |
| `.` | `.-.-.-.` | `.-.-.-` |
| `"` | `-:-` | `.-..-.` |

## Impact

- Internal project behavior remains coherent because both encoding and decoding use the same current mapping.
- External interoperability with standard Morse code is reduced for the affected symbols.
- Documentation and presentation should describe the current implementation as a project-specific Morse-based pipeline, not as a standards-compliant Morse encoder/decoder.

## Recommendation

Do **not** change the mapping automatically during structural refactoring.

Instead:

1. keep the current mapping for reproducibility;
2. add tests around the current behavior;
3. decide in a future phase whether to migrate to standard Morse;
4. if standardization is adopted later, do it as an explicit behavioral change with before/after validation.
