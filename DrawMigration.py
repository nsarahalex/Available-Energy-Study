import os
import sys
import ROOT
import PlotUtils

#insert path for modules of this package.
from config import PlotConfig
from config.AnalysisConfig import AnalysisConfig
from config.DrawingConfig import PLOTS_TO_MAKE,Default_Plot_Type,Default_Scale,DefaultPlotters,DefaultSlicer
from tools import Utilities,PlotTools
from tools.PlotLibrary import HistHolder

import numpy as np
ROOT.gStyle.SetPalette(ROOT.kBird)
ROOT.TH1.AddDirectory(False)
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

def DrawMigrationHistogram(h_migration, draw_as_matrix=True, coarse_contours=False, include_flows=True, no_text=False):
    #first_bin=0
    first_bin = 0 if include_flows else 1
    last_bin = h_migration.GetNbinsX() + 1 if include_flows else h_migration.GetNbinsX()
    nbins = h_migration.GetNbinsX() + 2 if include_flows else h_migration.GetNbinsX()

    # Create the migration matrix (no normalization)
    m_migration = ROOT.TMatrixD(nbins, nbins)
    tmp = h_migration.Clone("tmp")
    tmp.Reset()

    for y in range(first_bin, last_bin + 1):
        for x in range(first_bin, last_bin + 1):
            # Directly copy bin content, no normalization
            value = h_migration.GetBinContent(x, y)
            if include_flows:
                m_migration[y][x] = value
            else:
                m_migration[y - 1][x - 1] = value
            #print(x,y,value)
            tmp.SetBinContent(x, y, value)

    # Set axis labels
    tmp.GetXaxis().SetTitle("Reco Bins")
    tmp.GetYaxis().SetTitle("True Bins")
    tmp.GetZaxis().SetTitle("Bin Content")
    
    # Set title offsets (if necessary)
    tmp.GetXaxis().SetTitleOffset(1.0)
    tmp.GetYaxis().SetTitleOffset(1.0)
    tmp.GetZaxis().SetTitleOffset(1.0)

    # Coarse contours setup if needed
    if coarse_contours:
        contours = [
            0, 0.00001, 0.0002, 0.0003, 0.0004,
            25, 25.00001, 25.0002, 25.0003, 25.0004,
            50, 50.00001, 50.0002, 50.0003, 50.0004,
            75, 75.00001, 75.0002, 75.0003, 75.0004
        ]
        contours_array = np.array(contours, dtype=np.float64)
        tmp.SetContour(len(contours_array), contours_array)

    # Plot the matrix
    ROOT.gStyle.SetPaintTextFormat("2.0f")
    tmp.SetMarkerSize(2)
    #print(tmp)
    #if no_text:
    #    tmp.Draw("COLZ")
    #else:
    #    tmp.Draw("COLZ TEXT")
    return tmp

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
    standPOT = data_pot if data_pot is not None else mc_pot
    mc_hists = HistHolder("Electron Energy vs Pion Energy",mc_file,"Signal",True,mc_pot,standPOT)
    #mc_hists = HistHolder("IUE vs NCDt",mc_file,"Signal",True,mc_pot,standPOT)
    migration_hist = mc_hists.hists["NCDiff"]
    c1 = ROOT.TCanvas("c1","c1",1600,1200)
    tmp = DrawMigrationHistogram(migration_hist, draw_as_matrix=True, coarse_contours=False, include_flows=True, no_text=False)
    #tmp.SetContour(99)
    #tmp.SetContourLevel(99, 2500)
    c1.Update()
    ROOT.gStyle.SetTextSize(0.003)
    tmp.Draw("f{COLZ}")
    c1.SetRightMargin(0.20)
    #c1.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/IUE_Unnormalized_migration_"+str(weighting_playlist)+".png","png")
    c1.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Electron_Energy_vs_Pion_Energy_Signal_Unnormalized_migration_"+str(weighting_playlist)+".png","png")
    c1.Close()
