<p align="center"><img src="assets/logo.png" alt="Blood Height" width="280"></p>

# Blood Height

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Height speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

The spell reads one ledger (ledger) from a public node — the validated ledger by default, or one the caller names by index — and returns it in a normalized shape with provenance. The spell speaks exactly one method, `ledger`. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_height fixtures/policy-testnet.txt
HEIGHT ledger_index=794978 ledger_hash=80D9343298EF781351AAE3C88C8FB50532BF305C236970BCD0A2AF2FB786632B parent_hash=3FB7B80656BC83ADC7B8D6830E29CCD16B57892B18586BEBAC2C8065D318BD89 close_time=851558612 close_time_iso=2026-12-26T00:03:32Z total_coins_drops=99999987368894266 total_coins_xrp=99999987368.894266 account_hash=C310831317336842346851DE8EC1B379E52DE1429EABDB46EAB44AD3A6533A53 transaction_hash=206D464E12C55C8F541DA87CC3E5B20F607E2678BFA60B44379773B5AFB08BA6
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=794978 retrieved_unix=1798243416 validated=true
```

The full verdict set and the failure modes stand in [SPELL.md](SPELL.md) and in the source header of `main.blood`.

## Proof tier

The headline proof is a **live read**: a pinned ledger is immutable, so the cross-check's live pinned case compares the whole rendered line exactly against a control read of the same ledger. The live validated case takes the sequence the spell reports and verifies its hash against a control ledger read at that sequence.

## Caller

`height.py` is the independent cross-check. It ports the render to Python and runs the Blood binary against the lab double and against the live testnet node with a non-Blood control.

- `python3 height.py check` — every line must read AGREE

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **3 of 3**
- Binary: `blood_height`, 1,852,608 bytes, native ELF
- Lab run: Blood Mock served the recorded fixture (ledger 794088, captured 2026-12-25) and the spell rendered it whole
- Live run: the spell read pinned ledger 794088 from the live node and matched the control on every rendered field; the validated case's hash verified against a control read at the reported sequence
- Cross-check: `height.py check` — **AGREE** on all 5 cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
