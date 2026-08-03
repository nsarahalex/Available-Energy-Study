import ROOT
import PlotUtils
from tools.PlotLibrary import HistHolder
from tools import PlotTools
from config.AnalysisConfig import AnalysisConfig

ROOT.TH1.AddDirectory(False)
weighting_playlist=AnalysisConfig.playlist


def getPOTFromFile(filename):
    metatree = ROOT.TChain("Meta")
    if metatree.Add(filename,-1):
        return ROOT.PlotUtils.POTCounter().getPOTfromTChain(metatree)
    else:
        return None

def GetPOTScale(data_path,mc_path):
    pots = [None,None]
    for i,t in enumerate(["data","mc"]):
        path = [data_path,mc_path][i]
        try:
            pots[i]= getPOTFromFile(path) or getPOT(playlist,t,ntuple_tag)
        except KeyError:
            pots[i]=None
    pot_scale = pots[0]/pots[1] if pots.count(None) == 0 else 1.0
    print(pot_scale)
    return pot_scale

mc_path = "/exp/minerva/app/users/nalex/nccoh/Eavail/results/kin_dist_mc"+str(weighting_playlist)+"_collab1_MAD.root"
mc_file = ROOT.TFile.Open(mc_path)
data_path = "/exp/minerva/app/users/nalex/nccoh/Eavail/results/kin_dist_data"+str(weighting_playlist)+"_collab1_MAD.root"
data_file = ROOT.TFile.Open(data_path)

pot_scale = GetPOTScale(data_path,mc_path)

print("pot_scale=",pot_scale)

data_hists_needed = HistHolder("LeptonEnergy_vs_AvailableEnergy",data_file,"Diffractive",False)
mc_hists_needed = HistHolder("LeptonEnergy_vs_AvailableEnergy",mc_file,"Diffractive",True,pot=pot_scale)


#Bin width normalized
data_hists_needed.POTScale(False)
mc_hists_needed.POTScale(False)

data_hist = data_hists_needed.GetHist()
mc_hist = mc_hists_needed.GetHist()


#Slices of Eavail
data_sliced_hists = PlotTools.Make3Slice(data_hist,False,intervals =[8,3])
mc_sliced_hists = PlotTools.Make3Slice(mc_hist,False,intervals =[8,3])

nbins= data_sliced_hists[0].GetXaxis().GetNbins()
double_ratio_graph = ROOT.TGraphErrors()
point_idx = 0
for j in range(1,nbins+1):
    eel_center = data_sliced_hists[0].GetXaxis().GetBinCenter(j)
    print("eel_center=",eel_center) 
    data_val_signal = data_sliced_hists[0].GetBinContent(j)
    data_val_sideband = data_sliced_hists[1].GetBinContent(j)
    data_err_signal = data_sliced_hists[0].GetBinError(j)
    data_err_sideband = data_sliced_hists[1].GetBinError(j)
    
    mc_val_signal = mc_sliced_hists[0].GetBinContent(j)
    mc_val_sideband = mc_sliced_hists[1].GetBinContent(j)
    mc_err_signal = mc_sliced_hists[0].GetBinError(j)
    mc_err_sideband = mc_sliced_hists[1].GetBinError(j)
    
    #data/MC signal
    if data_val_signal!=0 and mc_val_signal!=0:
        g_ratio_signal = data_val_signal/mc_val_signal
        error_signal = abs(g_ratio_signal) * ((mc_err_signal / mc_val_signal) ** 2 + (data_err_signal / data_val_signal) ** 2) ** 0.5
    print("Data/MC Signal")
    print(f"Ratio = {g_ratio_signal}; Err = {error_signal}") 
    #data/MC sideband
    if data_val_sideband!=0 and mc_val_sideband!=0:
        g_ratio_sideband = data_val_sideband/mc_val_sideband
        error_sideband = abs(g_ratio_sideband) * ((mc_err_sideband / mc_val_sideband) ** 2 + (data_err_sideband / data_val_sideband) ** 2) ** 0.5
    print("Data/MC Sideband")
    print(f"Ratio = {g_ratio_sideband}; Err = {error_sideband}")
    #Signa/Sideband
    if g_ratio_signal!=0 and g_ratio_sideband!=0:
        double_ratio = g_ratio_signal/g_ratio_sideband
        error_double_ratio = abs(double_ratio)*((error_signal / g_ratio_signal) ** 2 + (error_sideband / g_ratio_sideband) ** 2) ** 0.5
        double_ratio_graph.SetPoint(point_idx, eel_center, double_ratio)
        double_ratio_graph.SetPointError(point_idx, 0, error_double_ratio)
        point_idx += 1
    print("Data/MC Signal/Sideband")
    print(f"Ratio = {double_ratio}; Err = {error_double_ratio}")
canvas = ROOT.TCanvas("c", "Ratio", 800, 600)
double_ratio_graph.SetMarkerStyle(20)
double_ratio_graph.SetMarkerColor(ROOT.kBlue)
double_ratio_graph.Draw("AP")
double_ratio_graph.SetTitle(f"{weighting_playlist}")
double_ratio_graph.GetXaxis().SetTitle("Eel(GeV)")
double_ratio_graph.GetYaxis().SetTitle("Double Ratio: Data/MC; Signal/Sideband")
double_ratio_graph.GetYaxis().SetTitleSize(0.045)       # Default is ~0.05
double_ratio_graph.GetYaxis().SetTitleOffset(1.5)
canvas.SaveAs(f"/exp/minerva/data/users/nalex/plot/Eavail/Double_Ratio_{weighting_playlist}.png")
#fit_func = ROOT.TF1("fit", "pol1", 1.5, 24)
#double_ratio_graph.Fit(fit_func, "W")
print(f"{weighting_playlist}")
double_ratio_graph.Fit("pol1")
#fit_func.Draw("same")
double_ratio_graph.Draw("AP")
title = ROOT.TLatex()
title.SetNDC()
title.SetTextSize(0.04)
title.SetTextAlign(22)
title.DrawLatex(0.5, 0.95, "FHC")
canvas.Update()
canvas.SaveAs(f"/exp/minerva/data/users/nalex/plot/Eavail/Double_ratio_fit_{weighting_playlist}.png")
