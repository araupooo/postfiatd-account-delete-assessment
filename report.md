# Postfiatd account delete and reserve recovery assessment

Pinned upstream: postfiatorg/postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.

## Source inventory [source]
- `src/xrpld/app/tx/detail/DeleteAccount.cpp#L56-L59` destination equal to source returns `temDST_IS_SRC`.
- `DeleteAccount.cpp#L71-L73` AccountDelete base fee is one owner reserve (`calculateOwnerReserveFee`).
- `DeleteAccount.cpp#L238-L242` missing destination `tecNO_DST`; destination requiring tag without tag `tecDST_TAG_NEEDED`.
- `DeleteAccount.cpp#L252-L258` deposit-auth destination without preauthorization returns `tecNO_PERMISSION`.
- `DeleteAccount.cpp#L270-L284` minted != burned NFTs, or owning NFT pages, returns `tecHAS_OBLIGATIONS`.
- `DeleteAccount.cpp#L287-L295` sequence within 255 of current ledger (`seqDelta=255`, `sfSequence + seqDelta > seq`) returns `tecTOO_SOON`, preventing replay after resurrection.
- `DeleteAccount.cpp#L315-L318` empty owner directory passes preclaim; owned objects otherwise block deletion.

## Harness cases [modelled]
Deterministic model in `harness/acctdel.py`, unedited output in `evidence/harness.log`:
valid-delete ACCEPT, dst-is-src REJECT temDST_IS_SRC, no-destination REJECT tecNO_DST, dst-tag-needed REJECT tecDST_TAG_NEEDED, deposit-auth-blocked REJECT tecNO_PERMISSION, too-soon REJECT tecTOO_SOON, boundary-allowed (seq 745, ledger 1000) ACCEPT, owns-objects REJECT tecHAS_OBLIGATIONS, unburned-nfts REJECT tecHAS_OBLIGATIONS, shrunk-manifest ABORT, manifest-tamper ABORT with full SHA-256 digests.

## Findings
1. **MEDIUM** [modelled] Deletion is irreversible and sends remaining balance to destination; a wrong destination/tag loses funds. Remediation: clients must confirm destination + tag and show net recovered reserve minus owner-reserve fee.
2. **LOW** [source] 256-ledger sequence-age rule (`tecTOO_SOON`) prevents replay if account is resurrected. Remediation: none; keep.
3. **LOW** [modelled] Owned objects/unburned NFTs block deletion (`tecHAS_OBLIGATIONS`), so reserve recovery requires cleanup first. Remediation: wallet cleanup checklist before delete.

## Claim-to-evidence index
- Self destination: [source] DeleteAccount.cpp#L56-L59; harness case=dst-is-src.
- Destination/tag/deposit-auth: [source] DeleteAccount.cpp#L238-L258; harness cases no-destination, dst-tag-needed, deposit-auth-blocked.
- Sequence age: [source] DeleteAccount.cpp#L287-L295; harness cases too-soon, boundary-allowed.
- Obligations: [source] DeleteAccount.cpp#L270-L284/#L315-L318; harness cases owns-objects, unburned-nfts.
- Fee = owner reserve: [source] DeleteAccount.cpp#L71-L73; not modelled numerically [unsupported in harness].
- Manifest guards: harness cases shrunk-manifest and manifest-tamper, full digests in evidence/harness.log.

## Reproduction
`git clone <repo> && cd <repo> && bash run_all.sh` — verifies committed `evidence/SHA256SUMS` before regeneration, runs harness, regenerates and re-verifies manifest. Exit 0, `harness=PASS`.
