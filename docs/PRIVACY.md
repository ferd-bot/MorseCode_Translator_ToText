# Privacy Notes

## Face Anonymization for Presentation Assets

For presentation material and visual assets, faces were anonymized using adaptive Gaussian blur proportional to face size.

Configuration used:

- `blur_ratio = 0.35`
- minimum kernel size: `45x45`
- effective kernel range: from `45x45` up to `159x159`

## Rationale

Using a blur kernel proportional to face size avoids a fixed blur radius that can look too weak on large faces or too aggressive on small faces. This produces more uniform anonymization across different images and slide layouts.

## Repository Scope

This note applies to presentation material and derived visual assets prepared for academic or portfolio publication. It does not change the runtime behavior of the code in this repository.
