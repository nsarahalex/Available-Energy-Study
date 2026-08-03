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
from config.SystematicsConfig import CONSOLIDATED_ERROR_GROUPS,DETAILED_ERROR_GROUPS
from config.DrawingConfig import PLOTS_TO_MAKE,Default_Plot_Type,Default_Scale,DefaultPlotters,DefaultSlicer,Categories


mnvplotter = PlotUtils.MnvPlotter()
MNVPLOTTER = PlotUtils.MnvPlotter()
#CANVAS = ROOT.TCanvas("c2","c2",1600,1000)
SELECTED_SIDEBANDS = AnalysisConfig.sidebands
def GetBins(hist,print_results = True):
    bins = []
    for i in range(hist.GetSize()):
        bins.append(hist.GetBinContent(i))
    if print_results: print(hist,bins)
    return bins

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

CANVAS = ROOT.TCanvas("c2","c2",1600,1000)

def MakeDataMCStackedPlot(data_hist, mc_hists, color=None, title=None, legend = "TR", pot_scale=1.0, mnvplotter=MNVPLOTTER,canvas=CANVAS):
    TArray = ROOT.TObjArray()
    for i in range(len(mc_hists)):
        if color is not None:
            mc_hists[i].SetFillColor(color[i])
        if title is not None:
            mc_hists[i].SetTitle(title[i])
        TArray.Add(mc_hists[i])
    if data_hist is not None:
        mnvplotter.DrawDataStackedMC(data_hist,TArray,pot_scale,legend,"Data",0,0,1001)
    else:
        mnvplotter.DrawStackedMC(TArray,pot_scale,legend,0,0,1001)



def MakePlot(data_hists, mc_hists, subtracted_data_Eel,Eel_matrixpredicted,config, sideband="Signal"):
    # Scale the histograms
    config["scale"](data_hists)
    config["scale"](mc_hists)

    # Get configuration
    CanvasConfig = config.setdefault("canvasconfig", lambda x: True)
    PlotType = config.setdefault("plot_type", Default_Plot_Type)
    custom_tag = config["tag"] + PlotType if "tag" in config else PlotType
    args = DefaultPlotters[PlotType]["args"]
    hists = [data_hists.GetHist()]
    mc_list,color,title = mc_hists.GetCateList(Categories)
    Eel_error_mc_canvas = ROOT.TCanvas("c1","c1",1600,1200)
    PlotTools.MakeDataMCStackedPlot(data_hists.GetHist(), mc_list,color,title,"TR")
    subtracted_data_Eel.SetMarkerColor(8)
    subtracted_data_Eel.SetMarkerSize(1)
    subtracted_data_Eel.SetLineWidth(3)
    subtracted_data_Eel.SetLineColor(8)
    subtracted_data_Eel.Draw("SAME")
    

    Eel_matrixpredicted.SetMarkerColor(2)
    Eel_matrixpredicted.SetLineColor(2)
    Eel_matrixpredicted.SetLineWidth(3)
    Eel_matrixpredicted.Draw("SAME")
    
    legend = ROOT.gPad.GetPrimitive("TPave")  # Get the existing legend
    if legend:
        legend.AddEntry(subtracted_data_Eel, "Data after background subtraction", "lp")  # Add new entry
        legend.AddEntry(Eel_matrixpredicted,"Flux Normalized PionE","lp")

        legend.Draw()  # Redraw the legend
    Eel_error_mc_canvas.Print("/exp/minerva/app/users/nalex/nccoh/NCCoh-X-Sec/results_storage/flux_corrected_data_mcstack"+str(playlist)+".png","png")
    print(f"Plot {mc_hists.plot_name} made.")
    return True




playlist = AnalysisConfig.playlist
print("playlist=" ,playlist)
mc_path = "/exp/minerva/app/users/nalex/nccoh/NCCoh-X-Sec/tools/kin_dist_mc"+str(playlist)+"_collab1_fspline.root"
mc_file = ROOT.TFile.Open(mc_path)
data_path = "/exp/minerva/app/users/nalex/nccoh/NCCoh-X-Sec/tools/kin_dist_data"+str(playlist)+"_collab1_fspline.root"
data_file = ROOT.TFile.Open(data_path)
subtracted_data_path = "/exp/minerva/data/users/nalex/nu_e/kin_dist_data"+str(playlist)+"_subtracted_collab1_fspline.root"
subtracted_data_file = ROOT.TFile.Open(subtracted_data_path)
subtracted_data_Eel = subtracted_data_file.Eel.Clone()
print("subtracted_data_Eel=",subtracted_data_Eel)

flux_corrected_file = ROOT.TFile.Open("/exp/minerva/data/users/nalex/nu_e/"+str(playlist)+"_data_fluxcorrected.root")
fluxcorrected = flux_corrected_file.pionE_recovered.Clone()

pot_scale = GetPOTScale(data_path,mc_path)
print("pot_scale=", pot_scale)
mc_pot = getPOTFromFile(mc_path)
print("mc pot = " ,mc_pot)
data_pot = getPOTFromFile(data_path)
print("data pot = " , data_pot)
standPOT = data_pot if data_pot is not None else mc_pot
print("stand_pot = ", standPOT)

config = {
        "name": "Lepton Energy",
        "sideband_group":  SELECTED_SIDEBANDS,  # Ensure sideband_group is defined
        "scale" : lambda histHolder:histHolder.POTScale(True),
        }
mcEel_hists = HistHolder(config["name"] if "name" in config else config,mc_file,"Signal",True,mc_pot,standPOT)
dataEel_hist = HistHolder("Lepton Energy",data_file,"Signal",is_mc = False)

MakePlot(dataEel_hist,mcEel_hists,subtracted_data_Eel,fluxcorrected,config,"Signal")

mc_file.Close()
data_file.Close()


