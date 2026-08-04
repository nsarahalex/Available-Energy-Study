"""
  PlotLibrary.py:
   Define plots to be handled by MakePlotProcessors.
   Configure by PlotConfig

   Original author: J. Wolcott (jwolcott@fnal.gov)
                    May 2014
"""
import ROOT
import math
import traceback
from config import PlotConfig as pc
from config import SignalDef
from tools import TruthTools,Utilities

#Return None instead of raise Error when PlotConfig attribute not found. Such that each configuration don't have to have same set of attributs.
# All problem can be solved by another layer of indirection. :)
class ConfigDummyLoader():
    def __getattr__(self,item):
        try:
            return pc.__getattribute__(item)
        except AttributeError as e:
            print(e)
            return None

PlotConfig = ConfigDummyLoader()
#tags are treated in MyHistograms.MakePlotProcessors
# sideband: make the plot in sideband sample as well. Default is only signal sample
# truth_class : make the plot for different truth_categroy seperately, only works for mc of course
# mc_only: only make this plot for mc sample
# signal_only: only make this plot for true signal, only works for mc of course.

#tags for histograms that will be used to produce cross section.
reco_tags={"sideband","truth_class"}
migration_tags={"mc_only","signal_only"} 
truth_signal_tags={"mc_only","signal_only","ignore_selection","truth_class"}

#tags for histograms for various study
resolution_tags={"sideband","mc_only"}
truth_tags={"sideband","truth_class","mc_only"}

skip_sys = lambda universe: universe.ShortName() == "cv"

"""
How to define a new plot:
1) add a entry to PLOT_SETTINGS. format:
"name of plot":
{
"name" : the name of mnvHXD,
"title": the title of mnvHXD, "title;x-axis-lable;y-axis-lable",
"binning": the binning(s) of mnvHXD. [ binning for x-axis, binning for y-axis if 2D histogram ]
           binning is a list of bin edges for example: [0,1,2,] means two bins, 0-1 and 1-2.
"value_getter" : the function to get variable(s) to be filled to mnvHXD. [lambda function for x-variable, lambda function for y-variable if 2D,]
"tags" : giving tags to plot such that it will be treated specially in MakePlotProcessors.
         available tags at the time of writing are:
         "sideband" : make this plot for sideband region ( default is for signal region only)
         "mc_only" : only make this plot for mc samples.
         "truth_class" : make variants of this plot for each truth_class defined in SignalDef.py
"cuts" : list of lambda functions decide if a entry will be fill per universe/event. can be used to make additional cut for individual plot rather all plots.
}

2) add the name of this plot to HIST_TO_MAKE in PlotConfig.py

"""



DecMap = {
    "low" : lambda func, binning: Utilities.decorator_ReLU(func,binning[0]),
    "high" : lambda func, binning: Utilities.decorator_Cap(func,binning[-2]),
}


def VariantPlotsNamingScheme(*args):
    return "_".join(args)

def TranslateSettings(key): 
    if isinstance(key,str):
        settings = PLOT_SETTINGS[key].copy()  
    elif isinstance(key,dict):
        #make a new settings out of the dict 
        settings = key.copy() 
        for _ in settings["variables"]:
            var = VARIABLE_DICT[_] 
            settings.setdefault("binning",[]).append(var["binning"])
            tmp = var["value_getter"]
            if "dec" in var:
                for key in var["dec"]:
                    tmp = DecMap[key](tmp,var["binning"])

            settings.setdefault("value_getter",[]).append(tmp)
        settings["title"] = ";"+";".join(VARIABLE_DICT[_]["title"] for _ in settings["variables"])+ ";NEvents/GeV^{}".format(len(settings["variables"]))
        if "name" not in settings:
            settings["name"] = "_".join(VARIABLE_DICT[_]["name"] for _ in settings["variables"])
        del settings["variables"]

    return settings


VARIABLE_DICT = {
    "Visible Energy":
    {
        "name" : "Eavail",
        "title" : "E_{avail} (GeV)",
        "binning" : PlotConfig.VISIBLE_ENERGY_BINNING,
        #"binning" : PlotConfig.LOW_RECOIL_BIN_Q0,
        "value_getter" : lambda event: event.kin_cal.reco_visE
    },
    "Lepton Energy":
    {
        "name" : "Eel",
        "title" : "Reconstructed E_lep (GeV)", 
        "binning" : PlotConfig.ELECTRON_ENERGY_BINNING,
        "value_getter" : lambda event: event.kin_cal.reco_E_lep,
    },
    "True Visible Energy":
    {
        "name" : "tEavail",
        "title" : "True Available Energy",
        "binning" : PlotConfig.LOW_RECOIL_BIN_Q0,
        "value_getter" : lambda event: event.kin_cal.true_visE,
    },
    
}

PLOT_SETTINGS= {
    "Lepton Energy":
    {
        "name" : "Eel",
        "title" : "Lepton Energy; Downstream Cone Energy (GeV); dNEvents/dE_{cone}", 
        "binning" : [PlotConfig.ELECTRON_ENERGY_BINNING],  
        "value_getter" : [lambda event: event.kin_cal.reco_E_lep],    
        #"value_getter" : [lambda event: TruthTools.Print(event)], 
        "tags": reco_tags, 
    },

    "Visible Energy":
    {
        "name" : "Eavail",
        "title" : "Available Energy; E_{avail} (GeV); dNEvents/dE_{avail}",
        #"binning" : [PlotConfig.VISIBLE_ENERGY_BINNING],
        "binning" : [PlotConfig.VISIBLE_ENERGY_BINNING],
        #"value_getter" : [lambda event: TruthTools.EvailStudy(event)],
        "value_getter" : [lambda event: event.kin_cal.reco_visE],
        "tags": reco_tags
    },

    "True Visible Energy":
    {
        "name" : "tEavail",
        "title" : "Available Energy; E_{avail} (GeV); dNEvents/dE_{avail}",
        "binning" : [PlotConfig.LOW_RECOIL_BIN_Q0],
        "value_getter" : [lambda event: event.kin_cal.true_visE],
        "tags": truth_tags
    },

    "trueEavail_vs_recoEavail_truth_tag":
    {
    "name": "tEavail_vs_recoEavail_truth_tag",
    "title": "True Eavail vs. RecoEavail; trueE_{avail} (GeV); recoE_{avail} (GeV)",
    "binning": [PlotConfig.VISIBLE_ENERGY_BINNING, PlotConfig.VISIBLE_ENERGY_BINNING],
    "value_getter": [lambda event:event.kin_cal.true_visE, lambda event: event.kin_cal.reco_visE],
    "tags": truth_tags,
    },
    
    "trueEavail_vs_recoEavail_resolution_tag":
    {
    "name": "tEavail_vs_recoEavail_resolution_tag",
    "title": "True Eavail vs. RecoEavail; trueE_{avail} (GeV); recoE_{avail} (GeV)",
    "binning": [PlotConfig.VISIBLE_ENERGY_BINNING, PlotConfig.VISIBLE_ENERGY_BINNING],
    "value_getter": [lambda event:event.kin_cal.true_visE, lambda event: event.kin_cal.reco_visE],
    "tags": resolution_tags,
    },
    
    "LeptonEnergy_vs_AvailableEnergy":
    {
    "name": "Eel_vs_Eavail",
    "title": "Lepton Energy vs. Available Energy; Eel (GeV); Eavail (GeV)",
    "binning": [PlotConfig.ELECTRON_ENERGY_BINNING, PlotConfig.VISIBLE_ENERGY_BINNING],
    "value_getter": [lambda event:event.kin_cal.reco_E_lep,lambda event: event.kin_cal.reco_visE],
    "tags": reco_tags,
    },
    


    ################## 1D Migration Plots: ##################################


    "Visible Energy Migration":
    {
        "name" : "Eavail_migration",

        "title" : "Available Energy Migration; Reco E_{avail} (GeV); True E_{avail} (GeV)",
        #"binning" : [PlotConfig.LOW_RECOIL_BIN_AVAIL,
        #            PlotConfig.LOW_RECOIL_BIN_AVAIL],
        "binning" : [PlotConfig.LOW_RECOIL_BIN_Q0,
                     PlotConfig.LOW_RECOIL_BIN_Q0_Truth],
        "value_getter" : [lambda event: event.kin_cal.reco_visE,lambda event: event.kin_cal.true_visE],
        "tags":resolution_tags,
    },



}

#like histfolio, connect related histograms together
class HistHolder:
    def __init__(self, name, f, sideband, is_mc, pot=1.0,data_pot=None):
        #self.plot_name = TranslateSettings(name)["name"]
        #self.dimension = len(TranslateSettings(name)["value_getter"])
        # Try to load metadata from TranslateSettings
        try:
            settings = TranslateSettings(name)
            self.plot_name = settings["name"]
            self.dimension = len(settings["value_getter"])
        except KeyError:
            print(f"[WARN] '{name}' not found in PLOT_SETTINGS. Using fallback settings.")
            self.plot_name = name  # fallback to raw name
            self.dimension = 1     # assume 1D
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
        print("self=", self)
        if not self.valid:
            return None
        _mc_ints = []
        _colors= []
        _titles= []
        _styles = []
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
                _styles.append(config["style"])
        return _mc_ints,_colors,_titles,_styles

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
