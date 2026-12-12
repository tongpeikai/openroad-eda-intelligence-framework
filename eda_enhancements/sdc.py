"""Token-aware SDC constraint intelligence; reports semantics, not STA results."""
import re
def analyze_sdc(text):
    clocks=[]; generated=[]; exceptions=[]; delays=[]; warnings=[]; unsupported=[]; names=set(); targets=[]
    for line in text.splitlines():
        line=line.split('#',1)[0].strip(); x=line.split(); cmd=x[0] if x else ''
        if cmd=='create_clock':
            name=_opt(x,'-name'); target=_bracket_target(x); clocks.append({"name":name,"period":_opt(x,'-period'),"target":target}); targets += _refs(line)
            if name and name in names: warnings.append(f"duplicate clock: {name}")
            if name: names.add(name)
        elif cmd=='create_generated_clock': generated.append({"source":_opt(x,'-source'),"target":x[-1]})
        elif cmd in ('set_false_path','set_multicycle_path'): exceptions.append({"type":cmd,"args":x[1:]})
        elif cmd in ('set_input_delay','set_output_delay'): delays.append({"type":cmd,"value":x[1] if len(x)>1 else None,"clock":_opt(x,'-clock'),"targets":_refs(line)})
        elif cmd.startswith('set_') or cmd in ('current_design','set_clock_latency','set_clock_uncertainty'): unsupported.append(cmd)
    if not clocks: warnings.append('no primary clock')
    if clocks and not delays: warnings.append('clock exists but no I/O delays')
    if generated and not clocks: warnings.append('generated clock has no primary clock')
    if len(targets)!=len(set(targets)): warnings.append('duplicate clock target')
    return {"clocks":clocks,"generated_clocks":generated,"exceptions":exceptions,"io_delays":delays,"unsupported_commands":sorted(set(unsupported)),"warnings":warnings,"mode":"static_constraint_analysis"}
def _opt(tokens,key):
    try:return tokens[tokens.index(key)+1]
    except (ValueError,IndexError):return None
def _refs(line): return re.findall(r"get_(?:ports|clocks|pins)\s+([^\]]+)",line)
def _bracket_target(tokens): return tokens[-1] if tokens else None
