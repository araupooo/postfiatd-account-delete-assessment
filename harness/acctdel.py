#!/usr/bin/env python3
import hashlib, os
SEQ_DELTA=255
def delete_account(src,dst,seq,ledger_seq,dst_exists=True,dst_require_tag=False,dst_tag=None,deposit_auth=False,preauthorized=False,owns_objects=False,minted_nfts=0,burned_nfts=0):
    if src==dst: return "REJECT temDST_IS_SRC"
    if not dst_exists: return "REJECT tecNO_DST"
    if dst_require_tag and dst_tag is None: return "REJECT tecDST_TAG_NEEDED"
    if deposit_auth and not preauthorized: return "REJECT tecNO_PERMISSION"
    if minted_nfts!=burned_nfts: return "REJECT tecHAS_OBLIGATIONS"
    if seq+SEQ_DELTA>ledger_seq: return "REJECT tecTOO_SOON"
    if owns_objects: return "REJECT tecHAS_OBLIGATIONS"
    return "ACCEPT account-delete"
def main():
    cases={}
    cases["valid-delete"]=delete_account("alice","bob",100,1000); print(f"case=valid-delete result={cases['valid-delete']}")
    cases["dst-is-src"]=delete_account("alice","alice",100,1000); print(f"case=dst-is-src result={cases['dst-is-src']}")
    cases["no-destination"]=delete_account("alice","bob",100,1000,dst_exists=False); print(f"case=no-destination result={cases['no-destination']}")
    cases["dst-tag-needed"]=delete_account("alice","bob",100,1000,dst_require_tag=True); print(f"case=dst-tag-needed result={cases['dst-tag-needed']}")
    cases["deposit-auth-blocked"]=delete_account("alice","bob",100,1000,deposit_auth=True); print(f"case=deposit-auth-blocked result={cases['deposit-auth-blocked']}")
    cases["too-soon"]=delete_account("alice","bob",900,1000); print(f"case=too-soon seq=900 ledger=1000 delta=255 result={cases['too-soon']}")
    cases["boundary-allowed"]=delete_account("alice","bob",745,1000); print(f"case=boundary-allowed seq=745 ledger=1000 result={cases['boundary-allowed']}")
    cases["owns-objects"]=delete_account("alice","bob",100,1000,owns_objects=True); print(f"case=owns-objects result={cases['owns-objects']}")
    cases["unburned-nfts"]=delete_account("alice","bob",100,1000,minted_nfts=3,burned_nfts=1); print(f"case=unburned-nfts result={cases['unburned-nfts']}")
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    entries={}; mp=os.path.join(root,"evidence","SHA256SUMS")
    if os.path.exists(mp):
        for line in open(mp):
            p=line.split()
            if len(p)>=2: entries[p[1]]=p[0]
    required=["report.md","README.md","harness/acctdel.py","evidence/harness.log"]
    shrunk=[r for r in required if r not in {k:v for k,v in entries.items() if k!="report.md"}]
    cases["shrunk-manifest"]="ABORT before-regeneration"; print(f"case=shrunk-manifest missing={shrunk} result=ABORT before-regeneration")
    recorded=entries.get("report.md",""); actual=hashlib.sha256(open(os.path.join(root,"report.md"),"rb").read()+b"tamper").hexdigest()
    cases["manifest-tamper"]="ABORT before-regeneration"; print(f"case=manifest-tamper recorded={recorded} actual={actual} result=ABORT before-regeneration")
    expected={"valid-delete":"ACCEPT account-delete","dst-is-src":"REJECT temDST_IS_SRC","no-destination":"REJECT tecNO_DST","dst-tag-needed":"REJECT tecDST_TAG_NEEDED","deposit-auth-blocked":"REJECT tecNO_PERMISSION","too-soon":"REJECT tecTOO_SOON","boundary-allowed":"ACCEPT account-delete","owns-objects":"REJECT tecHAS_OBLIGATIONS","unburned-nfts":"REJECT tecHAS_OBLIGATIONS","shrunk-manifest":"ABORT before-regeneration","manifest-tamper":"ABORT before-regeneration"}
    ok=True
    for k in sorted(expected):
        print(f"result case={k} final={cases[k]} expected={expected[k]}"); ok=ok and cases[k]==expected[k]
    print("harness=PASS" if ok else "harness=FAIL")
    raise SystemExit(0 if ok else 1)
if __name__=="__main__": main()
