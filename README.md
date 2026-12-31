# Singularity clock: public exchange

The public side of the singularity clock at **https://s.areost.com/**.
The method, the frozen run records and the triage log live here, so anyone can read, cite and challenge them.

**Not a validated prediction.** Every reading is a stand-in (PROXY) for the real quantity, and the method has not passed its own backtests.

## What is here

| Path | What it is |
|---|---|
| `SPEC.md` | The method, byte for byte the revision the clock runs. Its SHA-256 is in `SPEC.sha256`. |
| `snapshots/<run_id>.json` | Frozen run records, identical to `https://s.areost.com/r/<run_id>.json`. A run file never changes once written. |
| `triage.json` | The public triage log: each challenge, its state and the decision. |
| `.github/ISSUE_TEMPLATE/` | The challenge form. |
| `.github/workflows/digest.yml` | A daily 07:00 Mountain Time digest of this repo's activity, sent to the maintainer. |

## Check the spec

```
sha256sum SPEC.md
```

The result must equal `SPEC.sha256` (0b61f4a94332…, revision 6) and the `spec_sha256` field of every snapshot made under this revision. Snapshots made under an earlier revision carry that revision's hash: the four from 18 and 19 December 2026 ran under revision 4 (25509a2d9309…).

## Challenge the method

Open an issue with the **Challenge the method** form: a better proxy, a flaw in the method, or evidence against the date.

- Each challenge gets a triage pass: adopt, enhance or deprecate.
- A change to the method is only a numbered SPEC revision, signed off by a person and written before the data it affects is seen.
- A result that looks wrong is not a reason to change the method.

You can also send a challenge from the bottom of https://s.areost.com/.

### Example: a limited-preview release

A frontier demonstration shown only in a limited preview (for example an agentic kernel or runtime, or a robotics demo with no public data) does not move the clock by itself.

- File it as a challenge of kind **A better proxy** (if it could become a measured series) or **Evidence against the date** (if it argues the date is wrong).
- It enters `triage.json` like any other proposal.
- The live reading changes only through a numbered SPEC revision, written before the data it affects is seen. Nothing edits a published reading or snapshot by hand.

## Follow along without giving an email

- Watch this repository (Releases, or All activity).
- Subscribe to the Atom feed: https://s.areost.com/feed.xml

## Open data

Read-only, and any site may fetch it (CORS `*`):

- https://s.areost.com/clock_current.json — the live reading
- `https://s.areost.com/r/<run_id>.json` — one frozen run
- https://s.areost.com/triage.json — the triage log
- https://s.areost.com/feed.xml — the Atom feed
- https://s.areost.com/embed/ — a small clock for other pages (`?compact=1`, `?theme=light`, `?run=<id>`)

## Privacy

- No subscriber emails, tokens or keys are in this repository or in its Actions logs.
- Email sign-ups on the site are stored in the site's own private database, never here.
- The digest's recipient address and the mail key are GitHub Actions secrets.

## License

Apache License 2.0. See [LICENSE](LICENSE) and [NOTICE](NOTICE).
