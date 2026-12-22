# WhatsAppKhata — Hinglish kirana chat → udhaar ledger

**Paste a kirana shop's WhatsApp chat export, get a clean per-customer credit (udhaar) ledger.**
Built by [Tushar Parihar](https://github.com/Zanster01) (Zanster Labs) · Python stdlib only · 100% offline · MIT

Small shops track credit in notebooks and WhatsApp chats, and the totals never match. WhatsAppKhata parses Hinglish messages like `bhaiya 200 ka atta likh lena` and `500 de diye` into accounting entries — credit, payment, or promise — and shows who owes what.

## Demo (fictional data)

```bash
python3 -m whatsappkhata examples/sample_chat.txt --csv summary.csv
```

```
WhatsAppKhata — udhaar ledger (fictional/demo data only)
Customer                  Credit      Paid   Balance  Promises
--------------------------------------------------------------
Amit Verma                   200         0       200  0
Ramesh Kumar                 600       500       100  0
Sunita Devi                  300       200       100  1
--------------------------------------------------------------
Total outstanding: Rs 400  | entries: 9 | unparsed lines: 1

Unparsed (check manually, never guessed):
  ? 22/12/26, 10:10 am - Amit Verma: bhaiya namaste, dukaan kab khulegi?
```

Or open **`demo.html`** in any browser — single file, works offline, nothing is uploaded.

## What it understands

| Message | Parsed as |
|---|---|
| `200 ka atta likh lena` | credit ₹200, item `atta` |
| `120 ki cheeni aur 80 ka dal likh lena` | two credits: ₹120 cheeni, ₹80 dal |
| `500 de diye` / `₹350 jama kar diye` | payment |
| `kal 200 de dungi` | **promise** — counted, but does *not* reduce balance |
| `dukaan kab khulegi?` | unparsed — flagged for manual check, never guessed |

Both WhatsApp export formats (`22/12/26, 10:15 am - Name: …` and `[22/12/26, 10:15:00 AM] Name: …`) and plain `Name: …` lines work. Options: `--csv summary.csv`, `--ledger-csv ledger.csv`, `--json`.

## Privacy

Offline-first by design: no network calls, no accounts, no real personal data in this repo — every example name/chat is fictional. A shop's ledger never leaves its own machine.

## Honest limitations (MVP)

- Rule-based Hinglish, not ML: unusual spellings (`likh lenaa`, Devanagari script) may land in "unparsed" — by design it flags instead of guessing.
- One customer = one exact name spelling; `Ramesh` vs `Ramesh Kumar` are not merged yet (entity resolution is V2).
- Amounts need digits (`200`), not words (`do sau`).
- Voice notes are not transcribed.

## Roadmap

- [ ] Name-variant merging (Ramesh / Ramesh Kr. / रमेश)
- [ ] Reminder message generator ("bhaiya, ₹100 baaki hai")
- [ ] Devanagari + amount-in-words support
- [ ] SheetSaaf CSV integration

## Tests

```bash
python3 -m unittest discover -s tests -v   # 11 tests
```

## License

MIT © 2026 Tushar Parihar
