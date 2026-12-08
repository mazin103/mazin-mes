# Try MES on a real project in under a minute

`demo/` is a small MES project (profile `lite`) that fails one check on purpose. You will watch
MES catch it, fix it, pass a gate, and produce a receipt you can verify offline.

Every command below was run in this repository, and the output is the real output.

```bash
cd demo
```

## 1. Validate: one real failure

```console
$ mes validate .
✔ All 9 required files present
✔ No SRS yet (allowed before G2)
✔ No gate passed yet (none)
✘ Broken link in docs/DISCOVERY.md: ROADMAP.md

Result: 1 errors, 0 warnings — profile=lite gate=none
```

`docs/DISCOVERY.md` ends with a link to `ROADMAP.md`, and no such file exists. The roadmap table
is already in section 4, so the line is simply wrong.

## 2. Fix that one reason

Delete the last line of section 4 in `docs/DISCOVERY.md`:

```diff
-The detail behind the phases is in [ROADMAP.md](ROADMAP.md).
```

## 3. Validate again: clean

```console
$ mes validate .
✔ All 9 required files present
✔ Relative links valid (3 links)
✔ No SRS yet (allowed before G2)
✔ No gate passed yet (none)

Result: 0 errors, 0 warnings — profile=lite gate=none
```

## 4. Advance a gate and get a receipt

The three `G0` items that apply to the `lite` profile are already ticked in
`checklists/QUALITY_GATES.md`, each with an evidence string. So the gate passes, and MES writes a
receipt:

```console
$ mes gate advance . G0
{
  "advanced": true,
  "previous_gate": "none",
  "current_gate": "G0",
  "outcome": "VERIFIED",
  "reason": null,
  "receipt": {
    "receipt_path": "/home/sandbox/mazin-mes/demo/.mes-artifacts/receipts/G0.json",
    "receipt_sha256": "54523aa3cabf6564f7e2b5d605233da41382e36bbc7021d4b4577a291f4565e5",
    "outcome": "VERIFIED"
  }
}
```

`receipt_path` shows the absolute path of the clone you ran it in. Everything else is the output
you will get.

A gate advance is not a checkbox someone can tick: if the competitors table were missing from
`docs/DISCOVERY.md`, the same command would refuse with
`G0: Competitors table in docs/DISCOVERY.md has 0 rows (requires >= 2)`.

## 5. Verify the receipt chain, offline

```console
$ mes verify .
{
  "status": "VERIFIED",
  "verified": true,
  "receipts": [
    {
      "target_id": "G0",
      "record_type": "gate",
      "outcome": "VERIFIED",
      "reason": null,
      "hash_intact": true,
      "chain_intact": true,
      "drifted_files": [],
      "signature_verified": null,
      "status": "VERIFIED"
    }
  ]
}
```

No network, no account, no server: `mes verify` re-hashes the files and walks the chain. Edit any
file the receipt covers and `hash_intact` or `drifted_files` will tell you.

## What just happened

- `.mes-artifacts/receipts/G0.json` holds the gate receipt, with the SHA-256 of every file it
  covers.
- `.mes-artifacts/receipts/chain.jsonl` links each receipt to the one before it.
- `mes.config.yml` now says `current_gate: G0`.

To start a project of your own:

```bash
mes init ./my-app --name "My App" --profile standard --mode new --auto
```
