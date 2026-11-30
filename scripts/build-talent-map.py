#!/usr/bin/env python3
"""Build public/data/venezuela-talent-map.json from data/venezuelan-bios.json.
Groups Venezuelan MLB players by birth state and city for the scouting blog post."""
import json, collections, pathlib
root = pathlib.Path(__file__).resolve().parent.parent
bios = json.load(open(root / "data/venezuelan-bios.json"))["players"]
VE_STATES = {"Distrito Federal","Carabobo","Zulia","Aragua","Lara","Anzoategui","Miranda","Bolivar","Sucre","Vargas","Guarico","Monagas","Falcon","Yaracuy","Trujillo","Portuguesa","Barinas","Merida","Tachira","Cojedes","Apure","Nueva Esparta","Delta Amacuro","Amazonas"}
PRETTY = {"Anzoategui":"Anzoátegui","Bolivar":"Bolívar","Guarico":"Guárico","Falcon":"Falcón","Merida":"Mérida","Tachira":"Táchira","Distrito Federal":"Caracas (Distrito Federal)","Vargas":"La Guaira (Vargas)"}
CITY = {"Cumana":"Cumaná","Ciudad Bolivar":"Ciudad Bolívar","Maturin":"Maturín","San Felix":"San Félix"}
def yr(d): return int(d[:4]) if d and d[:4].isdigit() else None
players=[]; abroad=[]
for pid,p in bios.items():
    rec={"name":p["name"],"city":CITY.get(p.get("birthCity") or "",p.get("birthCity") or ""),"debut":yr(p.get("debut")),"last":yr(p.get("last")),"hof":bool(p.get("hof"))}
    rec["seasons"]=(rec["last"]-rec["debut"]+1) if rec["debut"] and rec["last"] else 1
    rec["active"]=bool(rec["last"] and rec["last"]>=2025)
    st=p.get("birthState") or ""
    st={"Caradobo":"Carabobo","Valdez":"Sucre"}.get(st,st)  # Valdez = Guiria municipality, Sucre
    if st not in VE_STATES and st!="Lima": continue  # unknown/unparsed birthplace
    if st in VE_STATES: rec["state"]=PRETTY.get(st,st); players.append(rec)
    else: rec["state"]=st; abroad.append(rec)
def key(r): return (not r["hof"], -r["seasons"], r["name"])
by_state=collections.defaultdict(list)
for r in players: by_state[r["state"]].append(r)
states=[]
for st,rs in sorted(by_state.items(), key=lambda kv:-len(kv[1])):
    rs.sort(key=key)
    states.append({"state":st,"count":len(rs),"active":sum(r["active"] for r in rs),
      "recent":sum(1 for r in rs if r["debut"] and r["debut"]>=2021),
      "topCities":[c for c,_ in collections.Counter(r["city"] for r in rs if r["city"]).most_common(3)],
      "players":[{k:r[k] for k in ("name","city","debut","last","hof","active")} for r in rs]})
cities=collections.Counter((r["city"],r["state"]) for r in players if r["city"])
out={"_meta":{"source":"venezuelan-bios.json","total":len(players),"active":sum(r["active"] for r in players),"recent":sum(1 for r in players if r["debut"] and r["debut"]>=2021)},
 "states":states,
 "cities":[{"city":c,"state":s,"count":n} for (c,s),n in cities.most_common(15)],
 "abroad":[{k:r[k] for k in ("name","city","state","debut","last","active")} for r in sorted(abroad,key=key)]}
json.dump(out,open(root/"public/data/venezuela-talent-map.json","w"),ensure_ascii=False,indent=1)
print(out["_meta"]); print([(s["state"],s["count"],s["active"],s["recent"]) for s in states[:12]]); print(out["cities"][:12]); print([a["name"]+"/"+a["state"] for a in out["abroad"]])
for s in states[:10]: print(s["state"], [p["name"] for p in s["players"][:6]])
