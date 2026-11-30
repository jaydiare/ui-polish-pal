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
# Map: outline from data/geo/venezuela-outline.geo.json, simple equirectangular projection
S=50; LON0=-73.6; LAT0=12.5
def proj(lon,lat): return round((lon-LON0)*S,1), round((LAT0-lat)*S,1)
geo=json.load(open(root/"data/geo/venezuela-outline.geo.json"))["features"][0]["geometry"]
polys=geo["coordinates"] if geo["type"]=="MultiPolygon" else [geo["coordinates"]]
path=""
for poly in polys:
    ring=[proj(*pt) for pt in poly[0]]
    path+="M"+" L".join(f"{x},{y}" for x,y in ring)+"Z "
CENTER={"Caracas (Distrito Federal)":(-66.90,10.49),"Carabobo":(-68.0,10.18),"Zulia":(-71.64,10.65),"Aragua":(-67.6,10.25),"Lara":(-69.32,10.07),"Anzoátegui":(-64.68,10.13),"Miranda":(-66.4,10.25),"Bolívar":(-63.55,8.12),"Sucre":(-64.18,10.45),"La Guaira (Vargas)":(-66.93,10.6),"Guárico":(-67.35,9.9),"Falcón":(-69.67,11.4),"Monagas":(-63.18,9.75),"Yaracuy":(-68.74,10.34),"Trujillo":(-70.44,9.37),"Portuguesa":(-69.2,9.05),"Barinas":(-70.2,8.62),"Mérida":(-71.15,8.6),"Táchira":(-72.23,7.77),"Cojedes":(-68.58,9.66),"Apure":(-67.47,7.89),"Nueva Esparta":(-63.85,11.0),"Delta Amacuro":(-62.05,9.06),"Amazonas":(-67.62,5.66)}
out["map"]={"width":round((-59.4-LON0)*S),"height":round((LAT0-0.4)*S),"path":path.strip(),
  "points":[{"state":st["state"],"count":st["count"],"x":proj(*CENTER[st["state"]])[0],"y":proj(*CENTER[st["state"]])[1]} for st in states if st["state"] in CENTER]}
json.dump(out,open(root/"public/data/venezuela-talent-map.json","w"),ensure_ascii=False,indent=1)
print(out["_meta"]); print([(s["state"],s["count"],s["active"],s["recent"]) for s in states[:12]]); print(out["cities"][:12]); print([a["name"]+"/"+a["state"] for a in out["abroad"]])
for s in states[:10]: print(s["state"], [p["name"] for p in s["players"][:6]])
