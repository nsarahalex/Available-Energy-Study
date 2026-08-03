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


def apply_weight_to_2D(h2, w1d):
    """
    Apply weights defined in 1D histogram w1d (indexed by Eel bin)
    to the 2D histogram h2 (IUE vs Eel).
    Includes error-band universes.
    """
    if w1d is not None:
        nx = h2.GetNbinsX()
        ny = h2.GetNbinsY()
        # Central value    ###1, nx+1 ???
        for x in range(1, nx+1):
            for y in range(1, ny+1):
                w = w1d.GetBinContent(y)
                h2.SetBinContent(x, y, h2.GetBinContent(x,y) * w)

    # Vertical error bands
        for band_name in h2.GetVertErrorBandNames():
            band = h2.GetVertErrorBand(band_name)
            for u in range(band.GetNHists()):
                uni = band.GetHist(u)
                for x in range(1, nx+1):
                    for y in range(1, ny+1):
                        w = w1d.GetBinContent(y)
                        uni.SetBinContent(x,y, uni.GetBinContent(x,y) * w)



def weighfirstbin(h2,weight):
    nx = h2.GetNbinsX()
    ny = h2.GetNbinsY()
    

    xaxis = h2.GetXaxis()
    yaxis = h2.GetYaxis()

    print("=== X-axis bin ranges ===")
    for x in range(1, nx+1):
        low  = xaxis.GetBinLowEdge(x)
        high = xaxis.GetBinUpEdge(x)
        print(f"  X bin {x}: [{low}, {high}]")

    print("\n=== Y-axis bin ranges ===")
    for y in range(1, ny+1):
        low  = yaxis.GetBinLowEdge(y)
        high = yaxis.GetBinUpEdge(y)
        print(f"  Y bin {y}: [{low}, {high}]")

    # Central value
    for y in range(1, ny+1):
        h2.SetBinContent(2, y, h2.GetBinContent(2,y) * weight)

    # Vertical error bands
    for band_name in h2.GetVertErrorBandNames():
        band = h2.GetVertErrorBand(band_name)
        for u in range(band.GetNHists()):
            uni = band.GetHist(u)
            for y in range(1, ny+1):
                uni.SetBinContent(2,y, uni.GetBinContent(2,y) * weight)


def weighsecondbin(h2,weight):
    nx = h2.GetNbinsX()
    ny = h2.GetNbinsY()


    xaxis = h2.GetXaxis()
    yaxis = h2.GetYaxis()

    print("=== X-axis bin ranges ===")
    for x in range(1, nx+1):
        low  = xaxis.GetBinLowEdge(x)
        high = xaxis.GetBinUpEdge(x)
        print(f"  X bin {x}: [{low}, {high}]")

    print("\n=== Y-axis bin ranges ===")
    for y in range(1, ny+1):
        low  = yaxis.GetBinLowEdge(y)
        high = yaxis.GetBinUpEdge(y)
        print(f"  Y bin {y}: [{low}, {high}]")

    # Central value
    for y in range(1, ny+1):
        h2.SetBinContent(3, y, h2.GetBinContent(3,y) * weight)

    # Vertical error bands
    for band_name in h2.GetVertErrorBandNames():
        band = h2.GetVertErrorBand(band_name)
        for u in range(band.GetNHists()):
            uni = band.GetHist(u)
            for y in range(1, ny+1):
                uni.SetBinContent(3,y, uni.GetBinContent(3,y) * weight)
 
def get_category_weight(name,pizero, coherent, ncdiff, electron_nu):
    #print("types=", name)
    if name in ["NCPi0", "CCPi0"]:
        return pizero
    if name in ["NCCohPi0", "lowNCPi0"]:
        return coherent
    if name in ["NCDiff", "NPS1"]:
        return ncdiff
    if name in ["CCQElike", "notCCQElike"]:
        return electron_nu
    else:
        return None
        #return identity_hist


def project_IUE(h2):
    """
    Project weighted 2D histogram to IUE (X-axis).
    """
    h = h2.ProjectionX()

    return h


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
    



    add_pio_hist = Eavail_weight_hist.Clone("add_pio_weight")
    add_pio_hist.Reset()
    nbins = add_pio_hist.GetNbinsX()
    for b in range(1, nbins + 1):
        add_pio_hist.SetBinContent(b, 0.85)
        add_pio_hist.SetBinError(b, 0.0)    
    add_pio_hist.Print("All")
    

    add_nu_e_hist = Eavail_weight_hist.Clone("add_nu_e_weight")
    add_nu_e_hist.Reset()
    for b in range(1, nbins + 1):
        add_nu_e_hist.SetBinContent(b, 1.0)
        add_nu_e_hist.SetBinError(b, 0.0) 
    add_nu_e_hist.Print("All")

    weight_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_"+str(weighting_playlist)+"_weights_with_staterror.root"
    weight_file = ROOT.TFile.Open(weight_path)
    coherent = weight_file.coherent.Clone()
    pizero = weight_file.pizero.Clone()
    ncdiff = weight_file.ncdiff.Clone()
    electron_nu = weight_file.electron_neutrino.Clone()

    #print(type(Eavail_weight_hist))
    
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
        slice_hist = []
        category_names = list(Categories.keys())[::-1]
        weighted_mc_2D = []
        for histogra, name in zip(mc_list, category_names):
            h2w = histogra.Clone()
            if sideband != "Pi0" and name in ["NCPi0", "CCPi0"]:
                apply_weight_to_2D(h2w, Eavail_weight_hist)
            weight = get_category_weight(name,pizero, coherent, ncdiff, electron_nu)
            apply_weight_to_2D(h2w, weight)
            if name == "CCPi0":
                additional_weight = 0.8
                #apply_weight_to_2D(h2w,add_pio_hist)
                weighfirstbin(h2w,additional_weight)
            ###    weighsecondbin(h2w,0.9)
            if name == "NCPi0":
                additional_weight = 0.85
            #    apply_weight_to_2D(h2w,add_pio_hist)
                weighfirstbin(h2w,additional_weight)
            ###    weighsecondbin(h2w,0.9)
            if name == "CCQElike":
            #    apply_weight_to_2D(h2w,add_nu_e_hist)
                additional_weight = 1.6
                weighfirstbin(h2w,additional_weight)
            #if name == "notCCQElike":
            #    apply_weight_to_2D(h2w,add_nu_e_hist)
            #    additional_weight = 1.10
            #    weighfirstbin(h2w,additional_weight)
            ###if name == "NCCohPi0":
            ###    additional_weight = 2.22
            ###    weighfirstbin(h2w,additional_weight)
            ###if name == "NCDiff":
            ###    additional_weight = 0.8
            ###    weighfirstbin(h2w,additional_weight)
            weighted_mc_2D.append(h2w)
        

        mc_proj_list = []
        for h2w, name in zip(weighted_mc_2D, category_names):
            
            proj = project_IUE(h2w)
            mc_proj_list.append(proj)

        output_mc_file.cd()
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
        

    CopyCleanMetaTreeFromFile(mc_file, output_mc_file)
    output_mc_file.Close()

