import ROOT
import PlotUtils
from collections import OrderedDict
from config import PlotConfig
from tools.PlotLibrary import HistHolder
from tools import PlotTools
from config.SystematicsConfig import CONSOLIDATED_ERROR_GROUPS,DETAILED_ERROR_GROUPS
from PlotUtils import MnvPlotter
MNVPLOTTER = PlotUtils.MnvPlotter()

Default_Plot_Type="stacked"
Default_Scale = lambda histHolder:histHolder.POTScale(True)
DefaultSlicer = PlotTools.PrepareSlicer


# the order and color of each band in stacked plots defined here.
COLORS=ROOT.MnvColors.GetColors()
CVD_GRAYSCALE_15 = {
    # --- Group 1: Dark Tones (Luminance ~0% to 25%) ---
    'black':         ROOT.TColor.GetColor(0, 0, 0),          # 1. Absolute Darkest
    'deep_purple':   ROOT.TColor.GetColor(75, 0, 146),       # 2. Dark Blue-Purple
    'charcoal':      ROOT.TColor.GetColor(35, 35, 35),       # 3. Dark Gray
    'deep_teal':     ROOT.TColor.GetColor(0, 73, 73),        # 4. Dark Cyan/Green
    'mud_brown':     ROOT.TColor.GetColor(146, 73, 0),       # 5. Dark Orange/Brown

    # --- Group 2: Mid Tones (Luminance ~30% to 60%) ---
    'royal_blue':    ROOT.TColor.GetColor(0, 109, 219),      # 6. Deep Blue
    'olive':         ROOT.TColor.GetColor(109, 182, 0),      # 7. Mid Olive Green
    'mid_slate':     ROOT.TColor.GetColor(115, 115, 115),    # 8. Mid Gray
    'vermillion':    ROOT.TColor.GetColor(213, 94, 0),       # 9. Vibrant Red-Orange
    'bright_teal':   ROOT.TColor.GetColor(0, 146, 146),      # 10. Mid Cyan

    # --- Group 3: Light Tones (Luminance ~65% to 95%) ---
    'lavender':      ROOT.TColor.GetColor(182, 109, 255),    # 11. Light Purple
    'sky_blue':      ROOT.TColor.GetColor(136, 204, 238),    # 12. Soft Light Blue
    'rose_pink':     ROOT.TColor.GetColor(204, 121, 167),    # 13. Light Muted Pink
    'pale_yellow':   ROOT.TColor.GetColor(221, 204, 119),    # 14. Soft Amber/Yellow
    'light_pink':    ROOT.TColor.GetColor(255, 182, 219),    # 15. Lightest Accent
}

# Assign by strict luminance order to match your histogram stack
colors = [
    CVD_GRAYSCALE_15['black'],
    CVD_GRAYSCALE_15['deep_purple'],
    CVD_GRAYSCALE_15['charcoal'],
    CVD_GRAYSCALE_15['deep_teal'],
    CVD_GRAYSCALE_15['mud_brown'],
    CVD_GRAYSCALE_15['royal_blue'],
    CVD_GRAYSCALE_15['olive'],
    CVD_GRAYSCALE_15['mid_slate'],
    CVD_GRAYSCALE_15['vermillion'],
    CVD_GRAYSCALE_15['bright_teal'],
    CVD_GRAYSCALE_15['lavender'],
    CVD_GRAYSCALE_15['sky_blue'],
    CVD_GRAYSCALE_15['rose_pink'],
    CVD_GRAYSCALE_15['pale_yellow'],
    CVD_GRAYSCALE_15['light_pink'],
]



Categories = OrderedDict()
Categories["NCDiff"] = {
    "title":"NC Diffractive #pi^{0}",
    "color" : colors[0], #COLORS[2]
    "style" : 3003 
}
"""
Categories["NonFiducial"] = {   
    "title":"Nonfiducial NC Diffractive #pi^{0}",
    "color":  colors[4], #ROOT.kGray,   
    "style":1001     
    }
"""
Categories["NCCohPi0"]= {
    "title": "NC Coherent #pi^{0}",
    "color" : colors[5], #COLORS[4]
    "style" : 3003
}

Categories["NCPi0"]= {
    "title": "NC Non-Coherent #pi^{0}",
    "color" : colors[7], #COLORS[5]
    "style":3008
}
Categories["CCPi0"]= {
    "title": "#nu_{#mu} CC #pi^{0}",
    "color" : colors[8], #COLORS[3]
    "style" : 1001
}
##Categories["CCPi0mid"]= {    
##    "title": "Not #nu_{e} CC #pi^{0} Pi0",
##    "color" : COLORS[6]
##}
##Categories["CCPi0high"]= {  #added for Eavail
##    "title": "Not #nu_{e} CC #pi^{0} Excluded",
##    "color" : COLORS[2]
##}
Categories["CCQElike"]={
    "title" : "CCQElike #nu_{e}",
    "color": colors[9], #COLORS[0]
    "style" : 3023
}
Categories["notCCQElike"]={
    "title" : "notCCQElike #nu_{e}",
    "color": colors[10], #COLORS[1]
    "style" : 3015
}
#Categories["NuEElastic"] = {
#    "title":"#nu+e elastic",
#    "color" : COLORS[6]
#}
#Categories["Other"] = {
#    "title":"Other",
#    "cate" : {"Other","NonPhaseSpace","NonFiducial","NuEElastic"},
#    "color" : COLORS[7]
#}
"""
Categories["NonPhaseSpace"] = {
    "title":"NonPhaseSpace",
    "color" : ROOT.kMagenta
}
Categories["NonFiducial"] = {
    "title":"NonFiducial",
    "color" : ROOT.kGray
}
"""
Categories["Other"] = {
    "title":"Others",
    "cate" : {"Other","NuEElastic","NonPhaseSpace","NonFiducial"},
    "color" : colors[14], #COLORS[7]
    "style" : 1001
}


SignalDecomposition = {
    "CCNuEQE" :
    {
        "title" : "CC #nu_{e}-QE",
        "color": COLORS[0]
    },
    "CCNuEDelta" : {
        "title" : "CC #nu_{e}-Delta",
        "color": COLORS[1]
    },
    "CCNuEDIS" : {
        "title" : "CC #nu_{e}-DIS",
        "color": COLORS[2]
    },
    "CCNuE2p2h" : {
        "title" : "CC #nu_{e}-2p2h",
        "color": COLORS[5]
    },
    "CCNuE": {
        "title" : "CC #nu_{e}-Other",
        "color": COLORS[3]
    },
    "Background" : {
        "title" : "Backgrounds",
        "cate": {"ExcessModel","NonFiducial","CCDIS","CCOther","NCCOH","NCRES","NCDIS","NCOther","NuEElastic","Other","CCNuEAntiNu","NonPhaseSpace"},
        "color": COLORS[4]
    }
    # "CCNuEAntiNu" : {
    #     "title" : "CC #bar{#nu_{e}}",
    #     "color": COLORS[4]
    # }
}

SignalBackground = {
    "Signal" :
    {
        "title" : "CC #nu_{e}",
        "cate": {
            "CCNuEQE","CCNuEDelta","CCNuEDIS","CCNuE2p2h","CCNuE"
        },
        "color": COLORS[0]
    },
    "Background" : {
        "title" : "Backgrounds",
        "cate": {"ExcessModel","NonFiducial","CCDIS","CCOther","NCCOH","NCRES","NCDIS","NCOther","NuEElastic","Other","CCNuEAntiNu","NonPhaseSpace"},
        "color": COLORS[4]
    }
}

NuEElasticCategory = {
    "Nu+e" :{
        "title": "nu+e",
        "cate" :{"NuEElastic"},
        "color":COLORS[1]
    },
    "CCNuE":
    {
        "title" : "CC #nu_{e}",
        "cate": {
            "CCNuEQE","CCNuEDelta","CCNuEDIS","CCNuE2p2h","CCNuE"
        },
        "color": COLORS[0]
    },
    "NCCOH":{
        "title" : "NCCoh",
        "color": COLORS[3]
    },
    "ExcessModel": {
        "title": "NC Diffractive",
        "color":COLORS[2]
    },
    "Other":{
        "title" : "Others",
        "cate": {"ExcessModel","NonFiducial","CCDIS","CCOther","NCRES","NCDIS","NCOther","Other","CCNuEAntiNu","NonPhaseSpace"},
        "color": COLORS[4]
    }
}

MODELS = {
    "MnvTune v1": {
        "errorband":(None,None),
        "color":COLORS[0]
    },
    "2p2h Tune (QE)": {
        "errorband":("Low_Recoil_2p2h_Tune",2),
        "color":COLORS[1]
    },
    "SuSA 2p2h" : {
        "errorband":("SuSA_Valencia_Weight",0),
        "color":COLORS[2]
    },
    "MK model": {
        "errorband": ("MK_model",0),
        "color":COLORS[7]
    },
    "Low Q2 Pion Joint": {
        "errorband" : ("LowQ2Pi_Joint",0),
        "color": COLORS[5]
    },
    "Low Q2 Pion NuPi0": {
        "errorband" : ("LowQ2Pi_NUPI0",0),
        "color": COLORS[6]
    }
}

DefaultPlotters={
    "comp":{"func": PlotTools.PrepareComp},
    "ratio":{"func": PlotTools.PrepareRatio},
    "err": {"func": PlotTools.PrepareErr,
            "args":(True,False,CONSOLIDATED_ERROR_GROUPS)},
    "stacked":{"func":PlotTools.PrepareStack,
               "args": (Categories,)},
    "diff":{"func":PlotTools.PrepareDiff},
    "migration":{"func":PlotTools.PrepareMigration},
    "sigdep":{"func":PlotTools.PrepareSignalDecompose,
              "args": (SignalDecomposition,True,False)},
    "errband":{"func":PlotTools.PrepareErrorBand},
    "model":{},
    "model_ratio" :{},
    "mcstack":{"func":PlotTools.PrepareMCStackforNimmy,
               "args": (Categories,)},
    
    }

PLOTS_TO_MAKE = [
    #{"name": "True Visible Energy",
    #  "plot_type":"mcstack",
    #  "scale" : lambda histHolder:histHolder.POTScale(True),
    #  "canvasconfig":PlotTools.Logy},
    #{"name":"Visible Energy",
    # "plot_type": "stacked",
    # "scale" : lambda histHolder:histHolder.POTScale(False)},
    #{"name":"Visible Energy",
    # "plot_type": "stacked",
    # "scale" : lambda histHolder:histHolder.POTScale(False),
    # "tag": "not_binwidth_normalized"},
    # #"canvasconfig":PlotTools.Logy},
    #{"name":"trueEavail_vs_recoEavail_truth_tag",
    # "plot_type":"stacked",
    # "slicer" :lambda hist:PlotTools.MakeSlicefor2Dplots(hist,True,interval1 = 19),
    # "scale" : lambda histHolder:histHolder.POTScale(False),
    # "tag": "not_binwidth_normalized"},
#    {"name":"trueEavail_vs_recoEavail_resolution_tag",
#     "plot_type":"migration",
#     "scale" : lambda histHolder:histHolder.POTScale(False),
#     "tag": "not_binwidth_normalized"},
    #{"name":"trueEavail_vs_recoEavail_truth_tag",
    # "plot_type":"migration",
    # "scale" : lambda histHolder:histHolder.POTScale(False),
    # "tag": "not_binwidth_normalized"},
    #{"name":"Front dEdX",
    # "plot_type":"stacked",
    # "scale" : lambda histHolder:histHolder.POTScale(False),
    # "tag": "not_binwidth_normalized"},#nimmy added this plot
    #{"name":"Front dEdX",
    # "plot_type":"stacked"}, 
#    {"name":"Lepton Energy",
#     "plot_type":"stacked",
#     "tag": "BWN",
#     "scale" : lambda histHolder:histHolder.POTScale(True)},
#    {"name":"Lepton Energy",
#     "plot_type":"stacked",
#     "tag": "not_BWN",
#     "scale" : lambda histHolder:histHolder.POTScale(False)},
#    {"name":"LeptonEnergy_vs_AvailableEnergy",
#      "plot_type": "stacked",
#      "slicer" :lambda hist:PlotTools.Make3Slice(hist,False,intervals =[3,5,3]),
#      "scale" : lambda histHolder:histHolder.POTScale(False),
#      "tag": "not_BWN_1"},
    #{"name":"LeptonEnergy_vs_AvailableEnergy",
    #  "plot_type": "stacked",
    #  "slicer" :lambda hist:PlotTools.Make3Slice(hist,False,intervals =[8,3]),
    #  "scale" : lambda histHolder:histHolder.POTScale(True),
    #  "tag": "BWN_1"},
    # {"name":"LeptonEnergy_vs_AvailableEnergy",
    #  "plot_type": "stacked",
    #  "slicer" :lambda hist:PlotTools.Make2DSlice(hist,True),
    #  "scale" : lambda histHolder:histHolder.POTScale(False),
    #  "tag": "not_BWN"},
    # {"name":"LeptonEnergy_vs_AvailableEnergy",
    #  "plot_type": "stacked",
    #  "slicer" :lambda hist:PlotTools.Make2DSlice(hist,True),
    #  "scale" : lambda histHolder:histHolder.POTScale(True),
    #  "tag": "BWN"},
    # {"name":"Visible Energy Migration",
    # "plot_type":"migration" },
     {"name":"Visible Energy",
     "plot_type": "stacked",
      "slicer":lambda hist:PlotTools.Make1DSlice(hist,intervals= [8,3]), #[3,5,3]),
     "scale" : lambda histHolder:histHolder.POTScale(False),
     #"canvasconfig":PlotTools.Axis_Max(60),
     "tag": "not_binwidth_normalized_slices"},
     {"name":"Visible Energy",
     "plot_type": "stacked",
     "slicer":lambda hist:PlotTools.Make1DSlice(hist,intervals=[8,3]),
     "scale" : lambda histHolder:histHolder.POTScale(True),
     #"canvasconfig":PlotTools.Axis_Max(3000),
     "tag": "BWN_slices"},
    # {"name":"SideExitingMuonEnergy",
    #  "plot_type": "stacked",
    #  "scale" : lambda histHolder:histHolder.POTScale(False),
    #  },
]

