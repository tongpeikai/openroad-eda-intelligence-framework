"""Cross-file technology consistency checks for LEF/LIB/SDC/platform config."""
import re
from pathlib import Path

def _blocks(text, keyword):
    if keyword.lower() == "macro":
        return [(m.group(1),m.group(2)) for m in re.finditer(r"\bMACRO\s+(\S+)(.*?)(?:\n\s*END\s+\1\b)",text,re.S|re.I)]
    if keyword.lower() == "cell":
        out=[]
        for m in re.finditer(r"\bcell\s*\(\s*([^\)]+)\s*\)\s*\{",text,re.S|re.I):
            depth=1; i=m.end()
            while i<len(text) and depth:
                depth += (text[i]=='{')-(text[i]=='}'); i+=1
            out.append((m.group(1),text[m.end():i-1]))
        return out
    if keyword.lower() == "pin":
        lef=list((m.group(1),m.group(2)) for m in re.finditer(r"\bPIN\s+(\S+)(.*?)(?:\n\s*END\s+\1\b)",text,re.S|re.I))
        lib=list((m.group(1),m.group(2)) for m in re.finditer(r"\bpin\s*\(\s*([^\)]+)\s*\)\s*\{(.*?)\}",text,re.S|re.I))
        return lef or lib
    return re.findall(rf"\b{keyword}\s+([^\s(]+)(.*?)(?=\n\s*end\s+{keyword}|\Z)", text, re.S|re.I)

def analyze_technology(lef, liberty, config=None, sdc=None, tech_lef=None):
    lt=Path(lef).read_text(errors="ignore"); ct=Path(liberty).read_text(errors="ignore")
    lefc={n for n,_ in _blocks(lt,"MACRO")}; libc={n for n,_ in _blocks(ct,"cell")}
    lef_pins={};
    for n,b in _blocks(lt,"MACRO"):
        lef_pins[n]={x for x,_ in _blocks(b,"PIN")}
    lib_pins={}
    for n,b in _blocks(ct,"cell"):
        lib_pins[n]={x for x,_ in _blocks(b,"pin")}
    common=lefc & libc
    power={"VDD","VSS","VPWR","VGND","VNW","VPB"}
    pin_differences={n:{"lef_only":sorted(lef_pins.get(n,set())-lib_pins.get(n,set())),"lib_only":sorted(lib_pins.get(n,set())-lef_pins.get(n,set()))} for n in common if lef_pins.get(n,set())!=lib_pins.get(n,set())}
    pin_mismatch={n:d for n,d in pin_differences.items() if set(d["lef_only"])-power or set(d["lib_only"])-power}
    tt=Path(tech_lef).read_text(errors="ignore") if tech_lef else lt
    layers=[]
    for name,body in re.findall(r"\bLAYER\s+(\S+)(.*?)(?=\n\s*END\s+\1\b)",tt,re.S|re.I):
        if re.search(r"\bTYPE\s+ROUTING",body,re.I):
            direction=re.search(r"\bDIRECTION\s+(\S+)",body,re.I); pitch=re.search(r"\bPITCH\s+([\d.]+)",body,re.I)
            if direction and pitch: layers.append({"name":name,"direction":direction.group(1),"pitch":float(pitch.group(1))})
    units=re.findall(r"\bDATABASE\s+MICRONS\s+(\d+)",tt,re.S|re.I)
    buses=re.findall(r"\b(bus\s*\(|bus_type\s*\(|\[[^]]+\])",ct,re.I)
    special=re.findall(r"\b(SPACING|OBS|ANTENNA[A-Z_]*)\b",lt,re.I)
    return {"lef_cells":len(lefc),"lib_cells":len(libc),"matched_cells":len(common),"lef_only_cells":sorted(lefc-libc),"lib_only_cells":sorted(libc-lefc),"pin_differences":pin_differences,"pin_mismatches":pin_mismatch,"power_pin_only_differences":{n:d for n,d in pin_differences.items() if n not in pin_mismatch},"routing_layers":layers,"lef_units_database_microns":int(units[0]) if units else None,"lib_bus_constructs":len(buses),"special_lef_constructs":len(special),"config_present":bool(config),"sdc_present":bool(sdc)}
