## Mine is a 2D plot, Eel v/s Lackner variable 
## Apply Eavail and Eel weights to get weighed Lackner distribution
## Save weighed lackner distribution and make plots

import os
print("cwd=",os.getcwd())
import sys

for path in sys.path:
    print(path)
import ROOT
import PlotUtils
import array
#insert path for modules of this package.
from config import PlotConfig
from config.DrawingConfig import Categories
from config.SignalDef import TRUTH_CATEGORIES
from config.AnalysisConfig import AnalysisConfig
from config.DrawingConfig import PLOTS_TO_MAKE,Default_Plot_Type,Default_Scale,DefaultPlotters,DefaultSlicer
from tools import Utilities,PlotTools
from config.SystematicsConfig import CONSOLIDATED_ERROR_GROUPS
from tools.PlotLibrary import HistHolder
MNVPLOTTER = PlotUtils.MnvPlotter()
mnvplotter = PlotUtils.MnvPlotter()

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
def GetTLegend(pad):
    tlist = pad.GetListOfPrimitives()
    for i in tlist:
        if (isinstance(i,ROOT.TLegend)) :
            pad.RecursiveRemove(i)
            pad.Update()
            return i
    return None

def CopyCleanMetaTreeFromFile(source_file, output_file):
    old_tree = source_file.Get("Meta")

    if not old_tree:
        print("No Meta tree found!")
        return
    output_file.cd()
    new_tree = ROOT.TTree("Meta", "Cleaned Meta tree")

    pot_val = array.array('d', [0.0])  # POT_Used is a double
    new_tree.Branch("POT_Used", pot_val, "POT_Used/D")

    n_entries = old_tree.GetEntries()
    old_tree.SetBranchStatus("*", 0)
    old_tree.SetBranchStatus("POT_Used", 1)
    old_tree.SetBranchAddress("POT_Used", pot_val)

    for i in range(n_entries):
        if old_tree.GetEntry(i) > 0:
            new_tree.Fill()
        else:
            print(f"Skipping corrupted entry {i}")

    new_tree.Write()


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
    print("mc_pot=",mc_pot,"data_pot=",data_pot,"standPOT=",standPOT) 
    Eavail_weight_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_"+str(weighting_playlist)+"_Eavail_weight.root"
    Eavail_weight_file = ROOT.TFile.Open(Eavail_weight_path)
    Eavail_weight_hist = Eavail_weight_file.Eavail_Eel_weight_hist.Clone()

    weight_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_"+str(weighting_playlist)+"_weights_with_staterror.root"
    weight_file = ROOT.TFile.Open(weight_path)
    coherent = weight_file.coherent.Clone()
    pizero = weight_file.pizero.Clone()
    ncdiff = weight_file.ncdiff.Clone()
    electron_neutrino = weight_file.electron_neutrino.Clone()

    print(type(Eavail_weight_hist))
    
    output_mc_root_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/Eel_weighted_IUE_mc"+str(weighting_playlist)+".root"
    output_mc_file = ROOT.TFile(output_mc_root_path, "RECREATE")
    
    ##Write everything to new file
    #for key in mc_file.GetListOfKeys():
    #    name = key.GetName()
    #    if name == "Meta":
    #        continue
    #    obj = key.ReadObj()
    #    output_mc_file.cd()
    #    obj.Write()

    #Weigh
    
    name = list(Categories.keys())[::-1]
    sideband_map = {}
    sideband_group =  ["Signal", "Coherent", "Pi0","Electron_Neutrino"] #config.setdefault("sideband_group",["Signal"]+SELECTED_SIDEBANDS)
    for sideband in sideband_group:
        data_hists = HistHolder("Inline Upstream vs Electron Energy",data_file,sideband,False,data_pot,standPOT)
        mc_hists = HistHolder("Inline Upstream vs Electron Energy",mc_file,sideband,True,mc_pot,standPOT)
        #mc_hists.POTScale(False)
        #data_hists.POTScale(False)
        mc_list,color,title = mc_hists.GetCateList(Categories)
        #print("title=",title)
        #print("color=",color)
        c1 = ROOT.TCanvas("c1","c1",1600,1200)
        #print("data_hists=",data_hists.GetHist())
        data_list = PlotTools.Make2DSlice(data_hists.GetHist())
        data_histogram = data_hists.GetHist().ProjectionX()
        slice_hist = []
        category_names = list(Categories.keys())[::-1]
        #category names were printed in the reverse order
        #print("category_names22=",category_names)
        for histogra, name in zip(mc_list, category_names):
            #print("histogra=",histogra,"category_names=",name)
            slices = PlotTools.Make2DSlice(histogra)
            for hist in slices:
                #print("type of slice = ",type(hist))
                hist.AddMissingErrorBandsAndFillWithCV(Eavail_weight_hist)
            if sideband != "Pi0" and name in ["NCPi0", "CCPi0"]:
                for i, hist in enumerate(slices):
                    weight = Eavail_weight_hist.GetBinContent(i + 1)  # bin index starts at 1
                    hist.Scale(weight)
                    for vert_name in hist.GetVertErrorBandNames():
                        vert_band = hist.GetVertErrorBand(vert_name)
                        n_universes = vert_band.GetNHists()
                        for i_uni in range(n_universes):
                            uni_hist = vert_band.GetHist(i_uni)
                            uni_hist.Scale(weight)
            if name in ["NCPi0", "CCPi0"]:
                for i, hist in enumerate(slices):
                    #if i ==1:
                    #    print("Bin1 weight",pizero.GetBinContent(1))
                    #    pizero.SetBinContent(1,0.6)
                    #    print("Bin1 weight",pizero.GetBinContent(1))
                    pi0_weight = pizero.GetBinContent(i + 1) 
                    hist.Scale(pi0_weight)
                    for vert_name in hist.GetVertErrorBandNames():
                        vert_band = hist.GetVertErrorBand(vert_name)
                        n_universes = vert_band.GetNHists()
                        for i_uni in range(n_universes):
                            uni_hist = vert_band.GetHist(i_uni)
                            uni_hist.Scale(pi0_weight)
            if name in ["NCCohPi0","lowNCPi0"]:
                for i, hist in enumerate(slices):
                    coherent_weight = coherent.GetBinContent(i + 1)
                    hist.Scale(coherent_weight)
                    for vert_name in hist.GetVertErrorBandNames():
                        vert_band = hist.GetVertErrorBand(vert_name)
                        n_universes = vert_band.GetNHists()
                        for i_uni in range(n_universes):
                            uni_hist = vert_band.GetHist(i_uni)
                            uni_hist.Scale(coherent_weight)
            if name in ["NCDiff","NPS1"]:
                for i, hist in enumerate(slices):
                    ncdiff_weight = ncdiff.GetBinContent(i + 1)
                    hist.Scale(ncdiff_weight)
                    for vert_name in hist.GetVertErrorBandNames():
                        vert_band = hist.GetVertErrorBand(vert_name)
                        n_universes = vert_band.GetNHists()
                        for i_uni in range(n_universes):
                            uni_hist = vert_band.GetHist(i_uni)
                            uni_hist.Scale(ncdiff_weight)
            if name in ["CCQElike", "notCCQElike"]:
                for i, hist in enumerate(slices):
                    #if name == "CCQElike":
                    #    if i ==1:
                    #        print("Bin1 weight",electron_neutrino.GetBinContent(1))
                    #        electron_neutrino.SetBinContent(1,9)
                    #        print("Bin1 weight",electron_neutrino.GetBinContent(1))
                    electron_neutrino_weight = electron_neutrino.GetBinContent(i + 1)
                    hist.Scale(electron_neutrino_weight)
                    for vert_name in hist.GetVertErrorBandNames():
                        vert_band = hist.GetVertErrorBand(vert_name)
                        n_universes = vert_band.GetNHists()
                        for i_uni in range(n_universes):
                            uni_hist = vert_band.GetHist(i_uni)
                            uni_hist.Scale(electron_neutrino_weight) 
            slice_hist.append(slices)
            print("Done=",histogra)
        mc_proj_list = []
        output_mc_file.cd()
        #Add all slices to get the weighted projection 
        for cat_slices in slice_hist:
            summed = cat_slices[0].Clone()
            for slice_hist in cat_slices[1:]:
                summed.Add(slice_hist)
            mc_proj_list.append(summed)
        for hist, name in zip(mc_proj_list, category_names):
            #print("hist=",hist,"name=", name)
            if sideband == "Signal":    
                hist_name = f"InlineUpstream_Energy_{name}"
            else :
                hist_name = f"InlineUpstream_Energy_{sideband}_{name}"
            hist.SetName(hist_name)
            hist.SetTitle("InlineUpstream_Energy")
            hist.Write()
        total_hist = mc_proj_list[0].Clone()

        for hist in mc_proj_list[1:]:
            total_hist.Add(hist)
        if sideband == "Signal":
            total_hist.SetName(f"InlineUpstream_Energy")
        else:
            total_hist.SetName(f"InlineUpstream_Energy_{sideband}")
        total_hist.Write()
        
        PlotTools.MakeDataMCStackedPlot(data_histogram,mc_proj_list,color,title,"TR")
        c1.Update()
        ROOT.gStyle.SetTextSize(0.003)
        c1.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/notBWN_IUE"+str(sideband)+"_"+str(weighting_playlist)+".png","png")
        #PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
        #total_hist.GetVertErrorBand("Eavail_Sys").GetHist(0).Print("All")
        #total_hist.GetVertErrorBand("Flux").GetHist(0).Print("All")
        #PlotTools.MakeErrorBandPlot(total_hist,"Flux")
        #PlotTools.MakeErrPlot(total_hist)
        #c1.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/IUE_error"+str(sideband)+"_"+str(weighting_playlist)+".png","png")
        c1.Close()

    #hist = mc_file.Get(mc_hist_name).Clone()
    CopyCleanMetaTreeFromFile(mc_file, output_mc_file)
    output_mc_file.Close()

