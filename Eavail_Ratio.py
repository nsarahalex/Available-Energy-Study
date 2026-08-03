import ROOT
import PlotUtils
from tools.PlotLibrary import HistHolder
from config.AnalysisConfig import AnalysisConfig

import numpy as np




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

def Summing_bins(hist):
    bin_0 = hist.GetXaxis().FindBin(0) +2     # This is the first bin (0 GeV) + 2 third bin
    bin_05 = hist.GetXaxis().FindBin(0.5)  # This is the bin for 0.5 GeV
    bin_08 = hist.GetXaxis().FindBin(0.8) 
    print("bin_0=",bin_0,"bin_05=",bin_05,"bin_08=",bin_08)
    print("bin_0=",hist.GetXaxis().GetBinCenter(bin_0))
    print("bin_05=",hist.GetXaxis().GetBinCenter(bin_05))
    print("bin_08=",hist.GetXaxis().GetBinCenter(bin_08))
    print("bincontent=",[hist.GetBinContent(bin_x) for bin_x in range(bin_0, bin_05 )])
    print("bincontent2=",[hist.GetBinContent(bin_x) for bin_x in range(bin_05, bin_08 )])
    sum_lower = sum(hist.GetBinContent(bin_x) for bin_x in range(bin_0, bin_05 ))
    sum_upper = sum(hist.GetBinContent(bin_x) for bin_x in range(bin_05, bin_08 ))
    return(sum_lower,sum_upper)

weighting_playlist=AnalysisConfig.playlist

mc_path = "/exp/minerva/data/users/nalex/nu_e2/ROOTFILES/Eavail/kin_dist_mc"+str(weighting_playlist)+"_collab1_MAD.root"
mc_file = ROOT.TFile.Open(mc_path)
data_path = "/exp/minerva/data/users/nalex/nu_e2/ROOTFILES/Eavail/kin_dist_data"+str(weighting_playlist)+"_collab1_MAD.root"
data_file = ROOT.TFile.Open(data_path)
pot_scale = GetPOTScale(data_path,mc_path)
print("pot_scale=",pot_scale)
data_hists_needed = HistHolder("Visible Energy",data_file,"Diffractive",False,pot=1.0)
mc_hists_needed = HistHolder("Visible Energy",mc_file,"Diffractive",True,pot=pot_scale)

data_hists_needed.POTScale(False)
mc_hists_needed.POTScale(False)

data_hist = data_hists_needed.GetHist()
mc_hist = mc_hists_needed.GetHist()

data_below_point5,data_point5_to_point8 = Summing_bins(data_hist)
mc_below_point5,mc_point5_to_point8 = Summing_bins(mc_hist)

# Calculate the ratio of data to MC for each range
ratio_lower = data_below_point5 / mc_below_point5 if mc_below_point5 != 0 else data_below_point5 /0.01
ratio_upper = data_point5_to_point8/mc_point5_to_point8  if mc_point5_to_point8 !=0 else data_point5_to_point8/0.01

delta_ratio_lower = ratio_lower* np.sqrt(((np.sqrt(data_below_point5))/data_below_point5)**2 + ((np.sqrt(mc_below_point5))/mc_below_point5)**2)

delta_ratio_upper = ratio_upper*np.sqrt(((np.sqrt(data_point5_to_point8))/data_point5_to_point8)**2 + ((np.sqrt(mc_point5_to_point8))/mc_point5_to_point8)**2)
print("********************************************************")
print("DATA- POTSCALED MC RATIOS")
print(f"Ratio of data to mc (0.0 to 0.5 GeV): {ratio_lower:.4f} ± {delta_ratio_lower:.4f}")   #0.1
print(f"Ratio of data to mc (0.5 to 0.8 GeV): {ratio_upper:.4f} ± {delta_ratio_upper:.4f}")


