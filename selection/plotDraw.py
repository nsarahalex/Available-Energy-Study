import os
print("cwd=",os.getcwd())
import sys

for path in sys.path:
    print(path)
import ROOT
import PlotUtils

#insert path for modules of this package.
from config import PlotConfig
from config.DrawingConfig import Categories
from config.AnalysisConfig import AnalysisConfig
from config.DrawingConfig import PLOTS_TO_MAKE,Default_Plot_Type,Default_Scale,DefaultPlotters,DefaultSlicer
from tools import Utilities,PlotTools
from config.SystematicsConfig import CONSOLIDATED_ERROR_GROUPS
from tools.PlotLibrary import HistHolder
MNVPLOTTER = PlotUtils.MnvPlotter()
# Get This from Rob. Thanks Rob.
# This helps python and ROOT not fight over deleting something, by stopping ROOT from trying to own the histogram. Thanks, Phil!
# Specifically, w/o this, this script seg faults in the case where I try to instantiate FluxReweighterWithWiggleFit w/ nuE constraint set to False for more than one playlist
ROOT.TH1.AddDirectory(False)
SELECTED_SIDEBANDS = AnalysisConfig.sidebands
ROOT.gStyle.SetPalette(ROOT.kBird)
def getPOTFromFile(filename):
    metatree = ROOT.TChain("Meta")
    if metatree.Add(filename,-1):
        return ROOT.PlotUtils.POTCounter().getPOTfromTChain(metatree)
    else:
        return None

def GetPOTScale(data_path,mc_path): # If you're a future REU student reading this, I have no idea what this does but it works now
    pots = [None,None]
    for i,t in enumerate(["data","mc"]):
        path = [data_path,mc_path][i]
        try:
            pots[i]= getPOTFromFile(path)# or getPOT(playlist,t,ntuple_tag)
        except KeyError:
            pots[i]=None
    pot_scale = pots[0]/pots[1] if pots.count(None) == 0 else 1.0
    print("POT Scale:",pot_scale)
    return pot_scale


if __name__ == "__main__":
    #input knobs
    weighting_playlist=AnalysisConfig.playlist
    type_path_map = { t:AnalysisConfig.SelectionHistoPath(weighting_playlist,t =="data",False) for t in AnalysisConfig.data_types}
    mc_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_mc"+str(weighting_playlist)+"_collab1_fspline.root"
    mc_file = ROOT.TFile.Open(mc_path)
    data_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_data"+str(weighting_playlist)+"_collab1_fspline.root"
    data_file = ROOT.TFile.Open(data_path)
    pot_scale = GetPOTScale(data_path,mc_path)
    mc_pot = getPOTFromFile(mc_path)
    data_pot = getPOTFromFile(data_path)
    standPOT =  data_pot if data_pot is not None else mc_pot
    sideband_map = {}
    sideband_group =  ["Signal", "Coherent", "Pi0","Electron_Neutrino"] #,"Nu_mu_Sideexiting"] #config.setdefault("sideband_group",["Signal"]+SELECTED_SIDEBANDS)
    for sideband in sideband_group:
        data_hists = HistHolder("Lepton Energy",data_file,sideband,False,data_pot,standPOT)
        mc_hists = HistHolder("Lepton Energy",mc_file,sideband,True,mc_pot,standPOT)
        #data_hists = HistHolder("Inline Upstream Energy",data_file,sideband,False,data_pot,standPOT)
        #mc_hists = HistHolder("Inline Upstream Energy",mc_file,sideband,True,mc_pot,standPOT)
        mc_hists.POTScale(True)
        data_hists.POTScale(True)
        mc_list,color,title = mc_hists.GetCateList(Categories)
        c1 = ROOT.TCanvas("c1","c1",1600,1200)
        PlotTools.MNVPLOTTER.axis_maximum = 1100
        PlotTools.MakeDataMCStackedPlot(data_hists.GetHist(),mc_list,color,title,"TR")
        c1.Update()
        ROOT.gStyle.SetTextSize(0.003)
        #PlotTools.Logx(c1)
        #c1.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/BWN_IUE_"+str(sideband)+"_"+str(weighting_playlist)+".png","png")
        c1.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/BWN_Eel_"+str(sideband)+"_"+str(weighting_playlist)+".png","png")
        PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
        PlotTools.MakeErrPlot(mc_hists.GetHist())
        c1.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/IUE_error"+str(sideband)+"_"+str(weighting_playlist)+".png","png")
        #c1.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Eel_error"+str(sideband)+"_"+str(weighting_playlist)+".png","png")
        c1.Close()
