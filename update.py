import json, urllib.request, hashlib, os, zipfile, io
REPOS=[("Fenix46","kstuff-ng-14.23"),("Fenix46","ShadowMountPlus-14.23"),("earthonion","garlic-savemgr"),("drakmor","nanoDNS"),("ItsJokerZz","nexHEN"),("re4re43","OneShot"),("HSgod","ViceTuner"),("EchoStretch","kstuff-ng"),("KacperFR","Kacpers-PS5-Account-Activator"),("Edigax","ps5-14xx-host"),("Andrew-dll","AniketosHEN_2.0"),("re4re43","GTAVIAR")]
PICK={"ps5-14xx-host":"autoloader","Kacpers-PS5-Account-Activator":"activator","AniketosHEN_2.0":"aniketos","GTAVIAR":"ar14_pro_3amy"}
DESC={"kstuff-ng":"Official EchoStretch kstuff-ng for 14.xx incl. 14.23; alternative to Fenix46, GTA VI crashes reported for some on 14.23","AniketosHEN_2.0":"AniketosHEN HEN/Toolbox - WARNING: 14.23-14.42 offsets NOT console-tested by maintainer (tested 13.60); watch only","ps5-14xx-host":"Edigax 14.xx WebKit AutoLoader offline home-screen tile (ElNino) - experimental","GTAVIAR":"GTA VI Arabic (colloquial) AR14 Pro - game 01.003.001 only, PPSA01547/PPSA38500; tested 14.42/13.60, 14.23 NOT confirmed"}
def get(u):
    req=urllib.request.Request(u,headers={"Accept":"application/vnd.github+json","User-Agent":"ahmad-catalog"})
    tok=os.environ.get("GH_TOKEN")
    if tok: req.add_header("Authorization","Bearer "+tok)
    return json.load(urllib.request.urlopen(req))
payloads=[]
for owner,repo in REPOS:
    rel=get(f"https://api.github.com/repos/{owner}/{repo}/releases/latest")
    if repo=="OneShot":
        for r in get(f"https://api.github.com/repos/{owner}/{repo}/releases?per_page=20"):
            if any(a["name"].startswith("PPSA01547_to_PPSA38500") for a in r.get("assets",[])):
                rel=r; break
    info=get(f"https://api.github.com/repos/{owner}/{repo}")
    for a in rel.get("assets",[]):
        if repo=="kstuff-ng" and a["name"]!="kstuff-14xx.elf": continue
        if repo in PICK and PICK[repo] not in a["name"].lower(): continue
        if a["name"].lower().endswith(".zip"):
            data=urllib.request.urlopen(a["browser_download_url"]).read()
            z=zipfile.ZipFile(io.BytesIO(data))
            for n in z.namelist():
                if n.lower().endswith((".elf",".bin")) and "ps4" not in n.lower():
                    blob=z.read(n); os.makedirs("files",exist_ok=True)
                    fn=os.path.basename(n); open("files/"+fn,"wb").write(blob)
                    payloads.append({"id":f"{owner.lower()}-{repo.lower()}","name":repo,"description":DESC.get(repo) or info.get("description") or repo,"filename":fn,"version":rel["tag_name"].lstrip("v"),"url":f"https://raw.githubusercontent.com/muse-alfouzan/ahmad-payloads-catalog/main/files/{fn}","author":owner,"source":f"https://github.com/{owner}/{repo}","last_update":rel["published_at"][:10],"checksum":hashlib.sha256(blob).hexdigest(),"details_url":f"https://raw.githubusercontent.com/{owner}/{repo}/{info.get('default_branch','main')}/README.md"})
        if a["name"].lower().endswith((".elf",".bin")) and "ps4" not in a["name"].lower():
            digest=(a.get("digest") or "").replace("sha256:","")
            if not digest:
                data=urllib.request.urlopen(a["browser_download_url"]).read()
                digest=hashlib.sha256(data).hexdigest()
            payloads.append({"id":f"{owner.lower()}-{repo.lower()}","name":repo,"description":DESC.get(repo) or info.get("description") or repo,"filename":a["name"],"version":rel["tag_name"].lstrip("v"),"url":a["browser_download_url"],"author":owner,"source":f"https://github.com/{owner}/{repo}","last_update":rel["published_at"][:10],"checksum":digest,"details_url":f"https://raw.githubusercontent.com/{owner}/{repo}/{info.get('default_branch','main')}/README.md"})
# Pinned older GTAVIAR 5.0.0 for game 01.002.x (Ahmad's copy is 01.002.002); 6.0.0 needs 01.003.001
rel=get("https://api.github.com/repos/re4re43/GTAVIAR/releases/tags/500")
for a in rel.get("assets",[]):
    if a["name"]=="xGTA_ARr102.elf":
        digest=(a.get("digest") or "").replace("sha256:","")
        if not digest:
            digest=hashlib.sha256(urllib.request.urlopen(a["browser_download_url"]).read()).hexdigest()
        payloads.append({"id":"re4re43-gtaviar-500","name":"GTAVIAR-5.0.0","description":"GTA VI Arabic unified fusha/colloquial (choose in UI language settings) - developer claims old+new game versions, for 01.002.x; exact 01.002.002 unconfirmed","filename":a["name"],"version":"5.0.0","url":a["browser_download_url"],"author":"re4re43","source":"https://github.com/re4re43/GTAVIAR","last_update":rel["published_at"][:10],"checksum":digest,"details_url":"https://raw.githubusercontent.com/re4re43/GTAVIAR/main/README.md"})
seen=set(); payloads=[p for p in payloads if not (p["id"] in seen or seen.add(p["id"]))]
out={"name":"Ahmad Payloads","payloads":payloads}
open("payloads.json","w").write(json.dumps(out,indent=2)+"\n")
print(len(payloads),[p["filename"]+" "+p["version"] for p in payloads])
