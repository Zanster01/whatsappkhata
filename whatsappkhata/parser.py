"""Rule-based Hinglish parser. Stdlib only, offline, no personal data leaves the machine.

Understands WhatsApp export lines such as:
  22/12/26, 10:15 am - Ramesh Kumar: bhaiya 200 ka atta likh lena
  [22/12/26, 10:16:00 AM] Ramesh Kumar: 500 de diye
and plain "Name: message" lines.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, asdict
from collections import defaultdict

ITEMS=["atta","aata","chawal","dal","cheeni","chini","tel","doodh","sabzi","namak",
       "masala","biscuit","chai","sabun","shampoo","bread","anda","ande","aalu","aloo",
       "pyaaz","pyaz","ghee","ghi","suji","maida","besan","haldi","mirch","paneer","dahi"]
PAYMENT=[r"de diye",r"de diya",r"de di\b",r"diye\b",r"diya\b",r"payment",r"\bpaid\b",
         r"jama",r"bhej diye",r"bhej diya",r"transfer",r"clear kar",r"hisab clear",r"hisaab clear"]
PROMISE=[r"de dunga",r"de dungi",r"dunga",r"dungi",r"de denge",r"kal dunga",r"baad me dunga",r"baad mein dunga"]
CREDIT=[r"likh lena",r"likh lo",r"likh dena",r"udhaar",r"udhar",r"le gaya",r"le gayi",
        r"liya",r"li hai",r"de do",r"de dena",r"chahiye",r"khate me",r"khate mein",r"note kar"]
WA_RE=re.compile(r"^(?:\[?\d{1,2}[/-]\d{1,2}[/-]\d{2,4},?\s+[\d:]{4,8}\s*(?:am|pm|AM|PM)?\]?\s*-\s*|\[\d{1,2}[/-]\d{1,2}[/-]\d{2,4},?\s+[\d:]{4,8}\s*(?:am|pm|AM|PM)?\]\s*)([^:]{1,60}):\s*(.*)$")
PLAIN_RE=re.compile(r"^([^:]{1,60}):\s*(.*)$")
AMOUNT_RE=re.compile(r"(?:₹|rs\.?|inr)?\s*(\d[\d,]*)\s*(?:/-|rupees?|rupaye|rs\.?)?",re.I)

@dataclass
class Entry:
    customer:str; kind:str; amount:float; item:str=""; raw:str=""; date:str=""
    def to_dict(self): return asdict(self)

def _amount(text):
    # Prefer amount near ka/ke, rupee sign, or payment/credit verb; else first number.
    m=re.search(r"(\d[\d,]*)\s*(?:ka|ke|ki)\b",text,re.I)
    if m: return float(m.group(1).replace(",",""))
    m=re.search(r"(?:₹|rs\.?)\s*(\d[\d,]*)",text,re.I)
    if m: return float(m.group(1).replace(",",""))
    m=re.search(r"(\d[\d,]*)\s*(?:/-|rupees?|rupaye)\b",text,re.I)
    if m: return float(m.group(1).replace(",",""))
    nums=[float(x.replace(",","")) for x in re.findall(r"\b\d[\d,]*\b",text)]
    # ignore likely quantities/dates: keep plausible money values
    nums=[n for n in nums if n>=10]
    return nums[0] if nums else None

def _item(text):
    low=text.lower()
    m=re.search(r"\d[\d,]*\s*(?:ka|ke|ki)\s+([a-z]+)",low)
    if m and m.group(1) in ITEMS: return m.group(1)
    for it in ITEMS:
        if re.search(r"\b"+re.escape(it)+r"\b",low): return it
    return ""

def classify(text):
    """Return (kind, amount, item). kind: credit|payment|promise|unknown"""
    low=text.lower()
    amt=_amount(low)
    if amt is None: return ("unknown",None,_item(low))
    if any(re.search(p,low) for p in PROMISE): return ("promise",amt,_item(low))
    if any(re.search(p,low) for p in PAYMENT): return ("payment",amt,_item(low))
    if any(re.search(p,low) for p in CREDIT): return ("credit",amt,_item(low))
    if _item(low): return ("credit",amt,_item(low))  # "200 ka atta" alone = taken on credit in shop context
    return ("unknown",amt,_item(low))

def parse_chat(text):
    """Return (entries, unparsed_lines). Promises are entries but do not affect balance."""
    entries=[]; unparsed=[]
    for line in text.splitlines():
        line=line.strip()
        if not line: continue
        m=WA_RE.match(line) or PLAIN_RE.match(line)
        if not m:
            unparsed.append(line); continue
        customer,msg=m.group(1).strip(),m.group(2).strip()
        # skip WhatsApp system-ish senders
        if customer.lower() in {"you","messages and calls are end-to-end encrypted"}:
            continue
        # Multi-item credit: "120 ki cheeni aur 80 ka dal likh lena" -> two entries
        multi=re.findall(r"(\d[\d,]*)\s*(?:ka|ke|ki)\s+([a-z]+)",msg.lower())
        multi=[(float(a.replace(",","")),i) for a,i in multi if i in ITEMS]
        if len(multi)>1 and not any(re.search(x,msg.lower()) for x in PAYMENT+PROMISE):
            dm=re.match(r"\[?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",line)
            for amt2,item2 in multi:
                entries.append(Entry(customer=customer,kind="credit",amount=amt2,item=item2,raw=msg,date=dm.group(1) if dm else ""))
            continue
        kind,amt,item=classify(msg)
        if kind=="unknown" or amt is None:
            unparsed.append(line); continue
        date=""
        dm=re.match(r"\[?(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",line)
        if dm: date=dm.group(1)
        entries.append(Entry(customer=customer,kind=kind,amount=amt,item=item,raw=msg,date=date))
    return entries,unparsed

def summarise(entries):
    """Per-customer totals. balance = credit - payment (positive = customer owes shop)."""
    agg=defaultdict(lambda:{"customer":"","credit":0.0,"payment":0.0,"promises":0,"balance":0.0,"entries":0})
    for e in entries:
        a=agg[e.customer]; a["customer"]=e.customer; a["entries"]+=1
        if e.kind=="credit": a["credit"]+=e.amount
        elif e.kind=="payment": a["payment"]+=e.amount
        elif e.kind=="promise": a["promises"]+=1
        a["balance"]=round(a["credit"]-a["payment"],2)
        a["credit"]=round(a["credit"],2); a["payment"]=round(a["payment"],2)
    return sorted(agg.values(),key=lambda x:-x["balance"])
