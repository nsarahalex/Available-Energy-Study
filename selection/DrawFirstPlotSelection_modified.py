import os
print("cwd=",os.getcwd())
import sys

for path in sys.path:
    print(path)
import ROOT
import PlotUtils

#insert path for modules of this package.
from config import PlotConfig
from config.AnalysisConfig import AnalysisConfig
from config.DrawingConfig import PLOTS_TO_MAKE,Default_Plot_Type,Default_Scale,DefaultPlotters,DefaultSlicer
from tools import Utilities,PlotTools
from tools.PlotLibrary import HistHolder

# Get This from Rob. Thanks Rob.
# This helps python and ROOT not fight over deleting something, by stopping ROOT from trying to own the histogram. Thanks, Phil!
# Specifically, w/o this, this script seg faults in the case where I try to instantiate FluxReweighterWithWiggleFit w/ nuE constraint set to False for more than one playlist
ROOT.TH1.AddDirectory(False)
SELECTED_SIDEBANDS = AnalysisConfig.sidebands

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

def MakePlot(data_hists,mc_hists,config,sideband = "Signal"):
    #scale
    if "scale" in config:
        config["scale"](data_hists)
        config["scale"](mc_hists)
    else:
        Default_Scale(data_hists)
        Default_Scale(mc_hists)
    CanvasConfig = config.setdefault("canvasconfig",lambda x:True)
    PlotType = config.setdefault("plot_type",Default_Plot_Type)
    slicer = config.setdefault("slicer", DefaultSlicer(data_hists)) if PlotType!="migration" else PlotTools.IdentitySlicer 
    draw_seperate_legend = config.setdefault("draw_seperate_legend",data_hists.dimension!=1 and PlotType != "migration")
    try:
        custom_tag = config["tag"]+PlotType if "tag" in config else PlotType
        if PlotType == "custom":
            plotfunction,hists=config["getplotters"](data_hists,mc_hists)
        else:
            if "args" in config:
                args = config["args"]
            elif "args" in DefaultPlotters[PlotType]:
                args = DefaultPlotters[PlotType]["args"]
            else:
                args = None
            if args is None:
                plotfunction,hists = DefaultPlotters[PlotType]["func"](data_hists,mc_hists)
            else:
                plotfunction,hists = DefaultPlotters[PlotType]["func"](data_hists,mc_hists,*args)
            #for hist in hists:
            #    if isinstance(hist, (ROOT.PlotUtils.MnvH1D, ROOT.PlotUtils.MnvH2D)):
        #   #         #print(hist.GetVertErrorBandNames())
            #        hist.PopVertErrorBand("LowQ2Pi_None")
            #        hist.PopVertErrorBand("MK_model")
            #        hist.PopVertErrorBand("SuSA_Valencia_Weight")
            PlotTools.MakeGridPlot(slicer,plotfunction,hists,CanvasConfig,draw_seperate_legend)
            PlotTools.Print(AnalysisConfig.PlotPath(data_hists.plot_name,sideband,custom_tag))
            print("plot {} made.".format(data_hists.plot_name))
    except KeyError as e:
        print("plot {} not made.".format(data_hists.plot_name))
        print(e)
        return False
    return True

if __name__ == "__main__":
    #input knobs
    weighting_playlist=AnalysisConfig.playlist
    type_path_map = { t:AnalysisConfig.SelectionHistoPath(weighting_playlist,t =="data",False) for t in AnalysisConfig.data_types}
    mc_path = "/exp/minerva/data/users/nalex/nu_e2/ROOTFILES/Eavail/kin_dist_mc"+str(weighting_playlist)+"_collab1_MAD.root"
    mc_file = ROOT.TFile.Open(mc_path)
    print("mc_path=",mc_path)
    data_path = "/exp/minerva/data/users/nalex/nu_e2/ROOTFILES/Eavail/kin_dist_data"+str(weighting_playlist)+"_collab1_MAD.root" #fspline.root"
    data_file = ROOT.TFile.Open(data_path)
    print("data_path=",data_path)
    pot_scale = GetPOTScale(data_path,mc_path)
    print("pot_scale = ", pot_scale)
    mc_pot = getPOTFromFile(mc_path)
    print("mc pot = " ,mc_pot)
    data_pot = getPOTFromFile(data_path)
    print("data pot = " , data_pot)
    standPOT =  data_pot if data_pot is not None else mc_pot
    print("stand_pot = ", standPOT)
    sideband_map = {}
    for config in PLOTS_TO_MAKE:
        #sideband_group =  config.setdefault("sideband_group",["Signal"]+SELECTED_SIDEBANDS)
        sideband_group = ['Signal', 'Electron_Neutrino', 'Diffractive','Pi0'] 
        print("sideband_group = ", sideband_group)
        if isinstance(sideband_group,list):
            print("I'm here")
            for sideband in sideband_group:
                data_hists = HistHolder(config["name"] if "name" in config else config,data_file,sideband,False,data_pot,standPOT)
                mc_hists = HistHolder(config["name"] if "name" in config else config,mc_file,sideband,True,mc_pot,standPOT)
                MakePlot(data_hists,mc_hists,config,sideband)
        else:
            print("No,I'm here")
            #assuing sideband_group is a tuple of name, and list of sidebands
            sideband = sideband_group[0]
            sidebands = sideband_group[1]
            print("sidebands= " ,sidebands)
            data_hists = HistHolder(config["name"] if "name" in config else config,data_file,sidebands[0],False,data_pot,standPOT)
            mc_hists = HistHolder(config["name"] if "name" in config else config,mc_file,sidebands[0],True,mc_pot,standPOT)
            for _ in range(1,len(sidebands)):
                data_hists.Add(HistHolder(config["name"] if "name" in config else config,data_file,sidebands[_],False,data_pot,standPOT))
                mc_hists.Add(HistHolder(config["name"] if "name" in config else config,mc_file,sidebands[_],True,mc_pot,standPOT))
            MakePlot(data_hists,mc_hists,config,sideband)
