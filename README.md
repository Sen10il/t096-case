# T096 case

Enclosures for the Heltec Mesh Node T096, printed in PETG at 0.1 mm layers.

| Folder | What |
|---|---|
| `v3/` | Current design (Dec 2026): RAK 1W V3 family, one 21700 behind the board. `gen_t096.py` writes a SolidCraft command script; `solidcraft-cli run` builds the parametric `.sc`. |
| `onshape*/` | Earlier Onshape builders (V1, V2, V2.5). API keys are read from an env file outside the repo. |
| `concepts/`, `v2/` | Earlier concept generators. |

Build V3 (on the VPS):

```
cd v3 && python3 -I gen_t096.py > out_t096.json
solidcraft-cli run out_t096.json --save sc/t096_v3.sc --out sc/t096_v3.step
```

Generated files (`.sc`, `.step`, renders) are not committed; the scripts rebuild them.
