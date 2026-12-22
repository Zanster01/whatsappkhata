import argparse,csv,json,sys
from pathlib import Path
from .parser import parse_chat,summarise
def main(argv=None):
    p=argparse.ArgumentParser(prog="whatsappkhata",description="Hinglish kirana WhatsApp chat export -> udhaar ledger (offline).")
    p.add_argument("chat",help="chat export .txt file")
    p.add_argument("--csv",help="write per-customer summary CSV to this path")
    p.add_argument("--ledger-csv",help="write entry-by-entry ledger CSV to this path")
    p.add_argument("--json",action="store_true",help="print JSON instead of a table")
    a=p.parse_args(argv)
    text=Path(a.chat).read_text(encoding="utf-8",errors="replace")
    entries,unparsed=parse_chat(text); summary=summarise(entries)
    if a.csv:
        with open(a.csv,"w",newline="",encoding="utf-8") as f:
            wr=csv.DictWriter(f,fieldnames=["customer","credit","payment","balance","promises","entries"]); wr.writeheader(); wr.writerows(summary)
    if a.ledger_csv:
        with open(a.ledger_csv,"w",newline="",encoding="utf-8") as f:
            wr=csv.DictWriter(f,fieldnames=["date","customer","kind","amount","item","raw"]); wr.writeheader()
            for e in entries: wr.writerow({k:getattr(e,k) for k in wr.fieldnames})
    if a.json:
        print(json.dumps({"summary":summary,"entries":[e.to_dict() for e in entries],"unparsed":unparsed},indent=2,ensure_ascii=False)); return 0
    print("WhatsAppKhata — udhaar ledger (fictional/demo data only)")
    print(f"{'Customer':<22} {'Credit':>9} {'Paid':>9} {'Balance':>9}  Promises")
    print("-"*62)
    for s in summary:
        print(f"{s['customer']:<22} {s['credit']:>9.0f} {s['payment']:>9.0f} {s['balance']:>9.0f}  {s['promises']}")
    total=sum(s["balance"] for s in summary)
    print("-"*62); print(f"Total outstanding: Rs {total:.0f}  | entries: {len(entries)} | unparsed lines: {len(unparsed)}")
    if unparsed:
        print("\nUnparsed (check manually, never guessed):")
        for u in unparsed: print("  ?",u)
    return 0
if __name__=="__main__": sys.exit(main())
