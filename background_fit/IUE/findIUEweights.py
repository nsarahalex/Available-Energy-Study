## Mine is a 2D plot, Eel v/s Lackner variable 
## Apply Eavail and Eel weights to get weighed Lackner distribution
## Save weighed lackner distribution and make plots

import os
print("cwd=",os.getcwd())
import sys
import numpy as np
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
    
def get_category_weight(name,pizero, coherent, ncdiff, electron_nu,identity_hist):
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
    mc_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/Eel_weighted_IUE_mcNCDiffractive_RHC.root"
    mc_file = ROOT.TFile.Open(mc_path)
    data_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_dataNCDiffractive_RHC_collab1_fspline.root"
    data_file = ROOT.TFile.Open(data_path)
    pot_scale = GetPOTScale(data_path,mc_path)
    
    
    D_coh = data_file.InlineUpstream_Energy_Coherent.GetBinContent(2)
    D_diff = data_file.InlineUpstream_Energy.GetBinContent(2)
    D_nue = data_file.InlineUpstream_Energy_Electron_Neutrino.GetBinContent(2)
    D_pi0 = data_file.InlineUpstream_Energy_Pi0.GetBinContent(2)
    sideband_group =  ["Signal", "Coherent", "Pi0","Electron_Neutrino"]
    M_coh = HistHolder("Inline Upstream Energy",mc_file,"Coherent",True,pot_scale)
    M_nue = HistHolder("Inline Upstream Energy",mc_file,"Electron_Neutrino",True,pot_scale)
    M_diff = HistHolder("Inline Upstream Energy",mc_file,"Signal",True,pot_scale)
    M_pi0 = HistHolder("Inline Upstream Energy",mc_file,"Pi0",True,pot_scale)
    M_coh.POTScale(False)
    M_nue.POTScale(False)
    M_diff.POTScale(False)
    M_pi0.POTScale(False)


    mc_list_coh,color_coh,title_coh = M_coh.GetCateList(Categories)
    mc_list_diff,color_diff,title_diff = M_diff.GetCateList(Categories)
    mc_list_nue,color_nue,title_nue = M_nue.GetCateList(Categories)
    mc_list_pi0,color_pi0,title_pi0 = M_pi0.GetCateList(Categories)
    
    print(title_pi0)

    mc_path_2 = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/Eel_weighted_IUE_mcNCDiffractive_FHC.root"
    mc_file_2 = ROOT.TFile.Open(mc_path_2)
    data_path_2 = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_dataNCDiffractive_FHC_collab1_fspline.root"
    data_file_2 = ROOT.TFile.Open(data_path_2)
    pot_scale = GetPOTScale(data_path_2,mc_path_2) 

    D_coh_2 = data_file_2.InlineUpstream_Energy_Coherent.GetBinContent(2)
    D_diff_2 = data_file_2.InlineUpstream_Energy.GetBinContent(2)
    D_nue_2 = data_file_2.InlineUpstream_Energy_Electron_Neutrino.GetBinContent(2)
    D_pi0_2 = data_file_2.InlineUpstream_Energy_Pi0.GetBinContent(2)
    sideband_group =  ["Signal", "Coherent", "Pi0","Electron_Neutrino"]
    M_coh_2 = HistHolder("Inline Upstream Energy",mc_file_2,"Coherent",True,pot_scale)
    M_nue_2 = HistHolder("Inline Upstream Energy",mc_file_2,"Electron_Neutrino",True,pot_scale)
    M_diff_2 = HistHolder("Inline Upstream Energy",mc_file_2,"Signal",True,pot_scale)
    M_pi0_2 = HistHolder("Inline Upstream Energy",mc_file_2,"Pi0",True,pot_scale)
    M_coh_2.POTScale(False)
    M_nue_2.POTScale(False)
    M_diff_2.POTScale(False)
    M_pi0_2.POTScale(False)
    

    mc_list_coh_2,color_coh_2,title_coh_2 = M_coh_2.GetCateList(Categories)
    mc_list_diff_2,color_diff_2,title_diff_2 = M_diff_2.GetCateList(Categories)
    mc_list_nue_2,color_nue_2,title_nue_2 = M_nue_2.GetCateList(Categories)
    mc_list_pi0_2,color_pi0_2,title_pi0_2 = M_pi0_2.GetCateList(Categories)

    coefficients = np.array([
    [mc_list_coh[3].GetBinContent(2), mc_list_coh[4].GetBinContent(2),  mc_list_coh[5].GetBinContent(2)],# mc_list_coh[5].GetBinContent(2)], #,mc_list_coh[21].GetBinContent(2), mc_list_coh[22].GetBinContent(2)],  # D1
    [mc_list_diff[3].GetBinContent(2),mc_list_diff[4].GetBinContent(2),mc_list_diff[5].GetBinContent(2)],#mc_list_diff[5].GetBinContent(2)], #,mc_list_diff[21].GetBinContent(2),mc_list_diff[22].GetBinContent(2)],
    [mc_list_nue[3].GetBinContent(2),mc_list_nue[4].GetBinContent(2),mc_list_nue[5].GetBinContent(2)],#mc_list_nue[5].GetBinContent(2)],#,mc_list_nue[21].GetBinContent(2),mc_list_nue[22].GetBinContent(2)],
    [mc_list_pi0[3].GetBinContent(2),mc_list_pi0[4].GetBinContent(2),mc_list_pi0[5].GetBinContent(2)],#mc_list_pi0[5].GetBinContent(2)],#,mc_list_pi0[21].GetBinContent(2),mc_list_pi0[22].GetBinContent(2)],
    #[mc_list_coh_2[2].GetBinContent(2), mc_list_coh_2[3].GetBinContent(2),  mc_list_coh_2[4].GetBinContent(2), mc_list_coh_2[5].GetBinContent(2)],#, mc_list_coh_2[21].GetBinContent(2), mc_list_coh_2[22].GetBinContent(2)],
    #[mc_list_diff_2[2].GetBinContent(2),mc_list_diff_2[3].GetBinContent(2),mc_list_diff_2[4].GetBinContent(2),mc_list_diff_2[5].GetBinContent(2)],#,mc_list_diff_2[21].GetBinContent(2),mc_list_diff_2[22].GetBinContent(2)],
    #[mc_list_nue_2[2].GetBinContent(2),mc_list_nue_2[3].GetBinContent(2),mc_list_nue_2[4].GetBinContent(2),mc_list_nue_2[5].GetBinContent(2)],#, mc_list_nue_2[21].GetBinContent(2),mc_list_nue_2[22].GetBinContent(2)],
    #[mc_list_pi0_2[2].GetBinContent(2),mc_list_pi0_2[3].GetBinContent(2),mc_list_pi0_2[4].GetBinContent(2),mc_list_pi0_2[5].GetBinContent(2)]#, mc_list_pi0_2[21].GetBinContent(2),mc_list_pi0_2[22].GetBinContent(2)]
    ])                    
    targets = np.array([D_coh,D_diff,D_nue,D_pi0]) #,D_coh_2,D_diff_2,D_nue_2,D_pi0_2])
    w_optimal, residuals, rank, s = np.linalg.lstsq(coefficients, targets, rcond=None)
    print("Optimal weights:", w_optimal)
    print("Residuals (sum of squared errors):", residuals)


