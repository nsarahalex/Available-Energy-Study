import os
import sys
import ROOT
import PlotUtils
import math
import copy
from array import array
from collections import OrderedDict

from tools.PlotLibrary import HistHolder
from config.AnalysisConfig import AnalysisConfig
from tools import Utilities,PlotTools
from config.SignalDef import SIGNAL_DEFINATION
from config.SystematicsConfig import CONSOLIDATED_ERROR_GROUPS #,DETAILED_ERROR_GROUPS
from config.DrawingConfig import Categories

ROOT.gStyle.SetPalette(ROOT.kBird)
mnvplotter = PlotUtils.MnvPlotter()
MNVPLOTTER = PlotUtils.MnvPlotter()
#print(mnvplotter.error_summary_group_color_map)
#print(mnvplotter.error_band_color_map)
#CANVAS = ROOT.TCanvas("c2","c2",1600,1000)
SELECTED_SIDEBANDS = AnalysisConfig.sidebands
def GetBins(hist,print_results = True):
    bins = []
    for i in range(hist.GetSize()):
        bins.append(hist.GetBinContent(i))
    if print_results: print(hist,bins)
    return bins


CANVAS = ROOT.TCanvas("c2","c2",1600,1000)



playlist = AnalysisConfig.playlist
print("playlist=" ,playlist)
#mc_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_mc"+str(playlist)+"_collab1_fspline.root"
#mc_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/NCDiff/kin_dist_"+str(playlist)+"_eavail_weightedmc.root"
mc_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/Eel_weighted_IUE_mc"+str(playlist)+".root"
mc_file = ROOT.TFile.Open(mc_path)

data_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_data"+str(playlist)+"_collab1_fspline.root"
data_file = ROOT.TFile.Open(data_path)

pot_scale = Utilities.GetPOTScale(data_path,mc_path)
print("pot_scale=",pot_scale)
Sidebands = ["Signal","Coherent", "Electron_Neutrino", "Pi0"]
for sides in Sidebands:

    mcIUE_hists = HistHolder("Inline Upstream Energy",mc_file,sides,True,pot_scale) #mc_pot,standPOT)
    #dataIUE_hist = HistHolder("Lepton Energy",data_file,sides,False)
    dataIUE_hist = HistHolder("Inline Upstream Energy",data_file,sides,False)  #, data_pot,standPOT)
    mcIUE_hists.POTScale(True)
    dataIUE_hist.POTScale(True)
    print("mcIUE_hists=",mcIUE_hists)
    print("Categories=",Categories)
    mc_list_iue,color_iue,title_iue = mcIUE_hists.GetCateList(Categories)
    print("mc_list_iue=",mc_list_iue)
    c2 = ROOT.TCanvas("c1","c1",1600,1200)
    if sides != "Coherent":
        PlotTools.Logx(c2)
    PlotTools.MakeDataMCStackedPlot(dataIUE_hist.GetHist(),mc_list_iue,color_iue,title_iue,"TR")
    c2.Update()
    ROOT.gStyle.SetTextSize(0.003)
    #c2.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Weighed_BWN_IUE_0_"+str(sides)+"_"+str(playlist)+".png","png")
    #c2.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Weighed_BWN_IUE_1_"+str(sides)+"_"+str(playlist)+".png","png")
    #c2.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Weighed_BWN_IUE_2_"+str(sides)+"_"+str(playlist)+".png","png")
    c2.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Weighed_BWN_IUE_3_"+str(sides)+"_"+str(playlist)+".png","png")
    #PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
    #PlotTools.MakeErrPlot(mcIUE_hists.GetHist())
    #c2.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Weighed_IUE_error_1_"+str(sides)+"_"+str(playlist)+".png","png")
    c2.Close()
