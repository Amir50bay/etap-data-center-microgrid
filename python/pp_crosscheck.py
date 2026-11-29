"""pandapower cross-check of the ETAP Data_Center model (normal config, generators open).
Reads only the ETAP CSV exports in the same folder; loads/transformer data are taken from them.
Run from the repository root: python python/pp_crosscheck.py [folder_with_csv]
Default input: data/etap_export. Output: python/results/PP_vs_ETAP_*.csv"""
import sys, math
from pathlib import Path
import pandas as pd
import pandapower as pp
import pandapower.shortcircuit as sc

D = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "data" / "etap_export"
OUT = Path(__file__).resolve().parent / "results"
OUT.mkdir(exist_ok=True)
tw = pd.read_csv(D/"Two_Winding_Transformer.csv").set_index("Equipment ID")
mot = pd.read_csv(D/"Induction_Motor.csv").set_index("Motor ID")
stl = pd.read_csv(D/"Static_Load.csv").set_index("Heater ID")
bus_csv = pd.read_csv(D/"Bus.csv")

net = pp.create_empty_network(sn_mva=1)
b = {r["Equipment ID"]: pp.create_bus(net, vn_kv=r["Bus Voltage (kV)"], name=r["Equipment ID"])
     for _, r in bus_csv.iterrows() if "IT-" not in r["Equipment ID"]}   # IT buses are modelled as plain loads

# utilities: 500 MVAsc, X/R 10 at MV-A and MV-B (CB-UA, CB-UB closed)
for ub in ("MV-A", "MV-B"):
    pp.create_ext_grid(net, b[ub], vm_pu=1.0, s_sc_max_mva=500, rx_max=1/10, s_sc_min_mva=500, rx_min=1/10)

# transformer from→to as in ETAP connectivity (primary = HV bus)
links = {"TR1": ("MV-A","SWGR-A"), "TR2": ("MV-B","SWGR-B"), "TR3": ("MV-3","SWGR-3"),
         "US-1A": ("SWGR-A","LV-1A"), "US-1B": ("SWGR-B","LV-1B"),
         "US-2A": ("SWGR-A","LV-2A"), "US-2B": ("SWGR-B","LV-2B"),
         "US-MA": ("SWGR-A","MCC-A"), "US-MB": ("SWGR-B","MCC-B")}
# CB-3A closed: MV-A feeds MV-3 (bus tie, zero impedance in ETAP -> merge by a very short line)
pp.create_switch(net, b["MV-A"], b["MV-3"], et="b", closed=True, name="CB-3A")
for name, (hv, lv) in links.items():
    r = tw.loc[name]
    mva = r["Pri-Sec Rated Power"]
    z = r["Pri-Sec Impedance | Positive Sequence | Value"]
    xr = r["X/R Rating"]
    vkr = z/math.sqrt(1+xr**2)
    tap = float(r["Fixed Tap (%) | Primary"])
    pp.create_transformer_from_parameters(
        net, b[hv], b[lv], sn_mva=mva, vn_hv_kv=r["Primary | Voltage"], vn_lv_kv=r["Secondary | Voltage"],
        vk_percent=z, vkr_percent=vkr, pfe_kw=0, i0_percent=0, name=name,
        tap_changer_type="Ratio", tap_side="hv", tap_neutral=0, tap_min=-2, tap_max=2, tap_step_percent=2.5, tap_pos=int(round(tap/2.5)),
        vk0_percent=z, vkr0_percent=vkr, mag0_percent=100, mag0_rx=0, si0_hv_partial=0.9, vector_group="Dyn")

# loads. UPS: IT load / 96 % efficiency, input pf 0.9 (back-calculated from ETAP flows at US-1A/US-2A)
UPS_EFF, UPS_PF = 0.96, 0.90
q = lambda p, pf: p*math.tan(math.acos(pf))
it = {"IT-1": ["LV-1A","LV-1B"], "IT-2": ["LV-2A"], "IT-4": ["LV-2B"]}   # IT-1 is shared by UPS-1A and UPS-1B
for it_id, buses in it.items():
    p_in = stl.loc[it_id, "Rating (kW)"]/1000/UPS_EFF/len(buses)
    for lb in buses:
        pp.create_load(net, b[lb], p_mw=p_in, q_mvar=q(p_in, UPS_PF), name=f"UPS->{it_id}")
# static loads AUX-A/B: P, pf 0.9 ; motors: mechanical kW * loading / efficiency, pf 92.2 %
for hid, lb in (("AUX-A","MCC-A"), ("AUX-B","MCC-B")):
    p = stl.loc[hid,"Rating (kW)"]/1000; pp.create_load(net, b[lb], p_mw=p, q_mvar=q(p, stl.loc[hid,"% PF"]/100), name=hid)
for mid, lb in (("CH1","MCC-A"),("CH2","MCC-A"),("CH3","MCC-B"),("CH4","MCC-B")):
    r = mot.loc[mid]
    # lrc_pu = % locked-rotor current / 100; rx = R/X from starting pf 17.4 % (X/R = 5.65)
    pp.create_motor(net, b[lb], pn_mech_mw=r["Motor Rating | Value"]/1000, cos_phi=r["PF (100%)"]/100,
                    efficiency_percent=r["EFF (100%)"], loading_percent=r["% Loading 1"], lrc_pu=r["% Locked Rotor Current"]/100,
                    rx=1/5.65, vn_kv=r["Motor Voltage (kV)"], cos_phi_n=r["PF (100%)"]/100, efficiency_n_percent=r["EFF (100%)"], name=mid)

# ---------- load flow ----------
pp.runpp(net, algorithm="nr", init="flat", calculate_voltage_angles=True, max_iteration=50)
lf_pp = pd.DataFrame({"Bus": net.bus.name, "pp_V_percent": (net.res_bus.vm_pu*100).round(4), "pp_Angle_deg": net.res_bus.va_degree.round(4)})
etap_v = pd.read_csv(D/"LF_Bus_Voltages.csv").rename(columns={"V_percent":"ETAP_V_percent","Angle_deg":"ETAP_Angle_deg"})
cmp_v = lf_pp.merge(etap_v[["Bus","ETAP_V_percent","ETAP_Angle_deg"]], on="Bus", how="inner")
cmp_v["dV_percent"] = (cmp_v.pp_V_percent-cmp_v.ETAP_V_percent).round(4)
cmp_v["dAngle_deg"] = (cmp_v.pp_Angle_deg-cmp_v.ETAP_Angle_deg).round(4)
cmp_v.to_csv(OUT/"PP_vs_ETAP_LF_Bus_Voltages.csv", index=False)

etap_f = pd.read_csv(D/"LF_Branch_Flows.csv").set_index("Branch")
rows = []
for i, t in net.trafo.iterrows():
    n = t["name"]; res = net.res_trafo.loc[i]
    hv_mw, hv_mvar = res.p_hv_mw, res.q_hv_mvar
    e = etap_f.loc[n]
    # ETAP: for TR1-3 'From' = HV side; for US-xx 'To' = HV side (LV listed as From)
    e_hv_mw, e_hv_mvar = (e.From_MW, e.From_Mvar) if n.startswith("TR") else (e.To_MW, e.To_Mvar)
    rows.append([n, round(hv_mw,4), round(hv_mvar,4), e_hv_mw, e_hv_mvar, round(res.pl_mw*1000,3), e.Loss_kW])
cmp_f = pd.DataFrame(rows, columns=["Transformer","pp_HV_MW","pp_HV_Mvar","ETAP_HV_MW","ETAP_HV_Mvar","pp_Loss_kW","ETAP_Loss_kW"])
cmp_f["dMW"] = (cmp_f.pp_HV_MW-cmp_f.ETAP_HV_MW).round(4)
cmp_f.to_csv(OUT/"PP_vs_ETAP_LF_Transformer_Flows.csv", index=False)

# ---------- short circuit, IEC 60909 max, 3-phase ----------
sc.calc_sc(net, fault="3ph", case="max", ip=True, branch_results=False)
sc_pp = pd.DataFrame({"Bus": net.bus.name, "pp_Ikss_kA": net.res_bus_sc.ikss_ka.round(4), "pp_ip_kA": net.res_bus_sc.ip_ka.round(3)})
etap_sc = pd.read_csv(D/"SC_Bus_Faults.csv")[["Bus","Isc_sym_halfcycle_kA","Ipeak_kA"]].rename(columns={"Isc_sym_halfcycle_kA":"ETAP_Isc_sym_kA","Ipeak_kA":"ETAP_Ipeak_kA"})
cmp_sc = sc_pp.merge(etap_sc, on="Bus", how="inner")
cmp_sc["diff_percent"] = ((cmp_sc.pp_Ikss_kA/cmp_sc.ETAP_Isc_sym_kA-1)*100).round(1)
cmp_sc.to_csv(OUT/"PP_vs_ETAP_SC_Bus_Faults.csv", index=False)

pd.set_option("display.width", 200)
print("LOAD FLOW voltages\n", cmp_v.to_string(index=False))
print("\nTRANSFORMER flows (HV side)\n", cmp_f.to_string(index=False))
print("\nSC 3-phase\n", cmp_sc.to_string(index=False))
print("\nTotal pp source MW/Mvar:", net.res_ext_grid.p_mw.sum().round(3), net.res_ext_grid.q_mvar.sum().round(3))
