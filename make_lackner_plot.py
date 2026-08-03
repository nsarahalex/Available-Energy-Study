# Take weighed lackner plots and make plots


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
from config import SignalDef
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

def VariantPlotsNamingScheme(*args):
    return "_".join(args)

class HistHolder_Dupe:
    def __init__(self, name, f, sideband, is_mc, pot=1.0,data_pot=None):
        self.plot_name = name
        self.is_mc = is_mc
        self.hists= {}
        self.sideband=sideband
        self.pot_scale = data_pot/pot if (data_pot is not None and pot is not None) else pot
        self.valid = False
        self.bin_width_scaled = False
        self.POT_scaled =False
        if f is not None:
            self.valid = self.ReadHistograms(f)
    def ReadHistograms(self,f):
        variant_arg = [self.plot_name]
        if self.sideband != "Signal":
            variant_arg.append(self.sideband)
        namestring = VariantPlotsNamingScheme(*variant_arg)
        self.hists["Total"] = Utilities.GetHistogram(f, namestring)
        if self.is_mc:
            for cate in list(SignalDef.TRUTH_CATEGORIES.keys())+["Other"]:
                cate_namestring = VariantPlotsNamingScheme(*(variant_arg+[cate]))
                self.hists[cate]=Utilities.GetHistogram(f, cate_namestring)
                #print("cate=", self.hists)

        return self.hists["Total"] is not None


    def Scale(self, scale, bin_width_normalize):
        if not self.valid:
            return None
        if self.bin_width_scaled:
            raise ValueError("hist holder already scaled by bin_width")

        for k, v in self.hists.items():
            if v is not None:
                v.Scale(scale,"width" if bin_width_normalize else "")
        self.bin_width_scaled = bin_width_normalize

    def AreaScale(self,bin_width_normalize = False):
        if not self.valid:
            return None
        scale = 1.0/self.hists["Total"].Integral()
        self.Scale(scale,bin_width_normalize)


    def POTScale(self,bin_width_normalize = True):
        if not self.valid:
            return None

        if self.POT_scaled and self.pot_scale != 1.0:
            raise ValueError("hist holder alreay scaled by POT")

        for k, v in self.hists.items():
            if v is not None:
                v.Scale(self.pot_scale if self.is_mc else 1.0,"width" if bin_width_normalize else "")

        self.POT_scaled = True

    def GetCateList(self,grouping = None):
        if not self.valid:
            return None
        _mc_ints = []
        _colors= []
        _titles= []
        local_grouping = grouping
        for cate in list(local_grouping.keys())[::-1]:
            config = local_grouping[cate]
            hist = None
            if "cate" in config:
                for fine_cate in config["cate"]:
                    if not self.hists[fine_cate]:
                        continue
                    if hist is None:
                        hist = self.hists[fine_cate].Clone()
                    else:
                        hist.Add(self.hists[fine_cate])
            else:
                hist = self.hists[cate]

            if hist:
                hist.SetTitle(config["title"])
                _mc_ints.append(hist)
                _titles.append(config["title"])
                _colors.append(config["color"])
        return _mc_ints,_colors,_titles

    def GetHist(self):
        if not self.valid:
            return None
        return self.hists["Total"]

    def ResumTotal(self):
        self.hists["Total"].Reset("ICESM")
        for i in self.hists:
            if i=="Total":
                continue
            else:
                self.hists["Total"].Add(self.hists[i])
    def GetSumCate(self,cate_list):
        if len(cate_list) == 0:
            return None
        hnew = self.hists[cate_list[0]].Clone()
        for i in range(1,len(cate_list)):
            htmp = self.hists[cate_list[i]]
            if htmp:
                hnew.Add(htmp)
            else:
                continue
        return hnew

    def Add(self,hist_holder):
        if not isinstance(hist_holder,HistHolder):
            raise ValueError("Can only add histholder to histholder")
        for i in self.hists:
            if self.hists[i] and hist_holder.hists[i]:
                self.hists[i].Add(hist_holder.hists[i])
            else:
                print(i ,self.hists[i],hist_holder.hists[i])



CANVAS = ROOT.TCanvas("c2","c2",1600,1000)



playlist = AnalysisConfig.playlist
print("playlist=" ,playlist)
mc_path = "/exp/minerva/app/users/nalex/nccoh/CC-NuE-XSec/results_storage/weighed_lackner_NCCOH_22.root"
mc_file = ROOT.TFile.Open(mc_path)

data_path = "/exp/minerva/app/users/nalex/nccoh/CC-NuE-XSec/tools/kin_dist_data"+str(playlist)+"_collab1_fspline.root"
data_file = ROOT.TFile.Open(data_path)

pot_scale = Utilities.GetPOTScale(data_path,mc_path)
Sidebands = ["Signal","Diffractive", "Electron_Neutrino", "Pi0"]
for sides in Sidebands:
    mcEel_hists = HistHolder_Dupe("RecoWeighted_Epi_cospi",mc_file,sides,True,pot_scale)#,mc_pot,standPOT)
    dataEel_hist = HistHolder("RecoWeighted_Epi(1-cos(pi))",data_file,sides,False)  #, data_pot,standPOT) 
    mcEel_hists.ResumTotal()
    #mcEel_hists.POTScale(False)
    #dataEel_hist.POTScale(False)
    data_hist = PlotTools.ProjectionX(dataEel_hist.GetHist())
    print("data_hist=",data_hist)
    mc_list,color,title = mcEel_hists.GetCateList(Categories)
    c1 = ROOT.TCanvas("c1","c1",1600,1200)
    PlotTools.MakeDataMCStackedPlot(data_hist[0],mc_list,color,title,"TR")
    c1.Update()
    ROOT.gStyle.SetTextSize(0.003)
    c1.Print("/exp/minerva/app/users/nalex/nccoh/CC-NuE-XSec/results_storage/Weighed_notBWN_lackner_"+str(sides)+"_"+str(playlist)+".png","png")
    PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
    PlotTools.MakeErrPlot(mcEel_hists.GetHist())
    c1.Print("/exp/minerva/app/users/nalex/nccoh/CC-NuE-XSec/results_storage/Weighed_error_lackner_"+str(sides)+"_"+str(playlist)+".png","png")
    c1.Close()

