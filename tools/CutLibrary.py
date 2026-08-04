"""
    Analysis Cut Library that provide functions/class to be used in EventClassification.
    Cut value is configured in config/CutConfig.py

    Adapted from Jeremy's CutConfig.

    author: H. Su
    date: Jul 2019
"""


import array
import functools
import math
import ROOT

from config import CutConfig
from tools import TruthTools

class SelectionCut(object):
    def __init__(self, **kwargs):
        self.name = kwargs["name"]
        try:
            self._value_getter = kwargs["value_getter"]
        except KeyError:
            self._value_getter = functools.partial(lambda name, event, nprong: getattr(event, name), self.name)

        self._cut_fn = kwargs["cut_fn"]

        try:
            self._variable_range = kwargs["variable_range"]
        except KeyError:
            self._variable_range = None

    def Values(self, event, nprong=0):
        return self._value_getter(event, nprong)

    def DoesEventPass(self, event,nprong=0):
        #print("prong=", nprong, "PDG=", event.MasterAnaDev_hadron_isExiting[nprong])
        return self.DoValuesPass( self.Values(event, nprong) )

    def DoValuesPass(self, vals):
        return self._cut_fn(vals)

# these are used often.  just consolidate them here.
REQUIRE_POSITIVE_INT = lambda val: val >= 1
REQUIRE_UNITY_INT = lambda val: int(val) == 1  #val >= 1 and val < 2
REQUIRE_ZERO_INT = lambda val: int(val) == 0
VARIABLE_RANGE_01 = [-0.1,0.9,1.9] # for true/false varialbe, avoiding ambiguity


"""
  How to define a new cut:
1) add an entry to CUT_CONFIGS, format is :
  "name of cut" : {
   "value_getter" : lambada function for getting the cut variable,
   "cut_fn" : lambda function for determing if the cut varialbe passes.
  }
2) add the cut to the list of sample cuts in CutConfig.py 
"""

def CalcApothem(x,y):
    x=abs(x)
    y=abs(y)
    if ( x == 0 or y/x > 1/math.sqrt(3)):
        return (y+x/math.sqrt(3))/2*math.sqrt(3)
    else:
        return x

def t_Cut_Func(t_value):
    if t_value is not None:
        return t_value >= CutConfig.T_CUT
    else: return True
        
def PrintStuff1(event):
    print(event.GetEntry(),"Eavail_reco",event.kin_cal.reco_visE,"Eavail_true",event.kin_cal.true_visE) #,bool(IsCC(event) and IsPi0InFinalState(event) and IsSignalVisE(event)), event.mc_incoming, event.GetWeight())
    return True

CUT_CONFIGS = {
    "NoCut": {
        "value_getter": lambda event, nprong: None,
        "cut_fn": lambda val: True,
        "variable_range": VARIABLE_RANGE_01,
    },
    "Vertex_Z": {
        "value_getter": lambda event, nprong: event.vtx[2],
        "cut_fn": lambda val: CutConfig.FIDUCIAL_Z_RANGE[0] <= val <= CutConfig.FIDUCIAL_Z_RANGE[1],
        "variable_range": [100 * i for i in range(100)]
    },
    "Vertex_Apothem": {
        "value_getter":lambda event,nprong: CalcApothem(event.vtx[0],event.vtx[1]),
        "cut_fn": lambda val: val <= CutConfig.FIDUCIAL_APOTHEM,
        "variable_range": [10*i for i in range(120)]
    },
    "HasTracks": {
        "value_getter": lambda event, nprong: event.n_prongs>0,
        "cut_fn": REQUIRE_POSITIVE_INT,
        "variable_range": VARIABLE_RANGE_01,
    },
    
    "HasNoBackExitingTracks": {
        "cut_fn": REQUIRE_POSITIVE_INT,
        "variable_range": VARIABLE_RANGE_01,
    },

    "EMLikeTrackScore": {
        "value_getter": lambda event,n_prongs: event.prong_part_score,
        "cut_fn": lambda val: [_>=CutConfig.PID_SCORE_CUT for _ in val].count(True)>0,
        "variable_range": [0.1*i for i in range(5,11)]
    },
    
    "DSCalVisE" : {
        "value_getter": lambda event, nprong:
            # return None if there's HCAL energy but not ECAL energy...
            event.prong_HCALVisE[nprong]/event.prong_ECALVisE[nprong] if event.prong_ECALVisE[nprong] > 0.1 else (1e10 if event.prong_HCALVisE[nprong] > 0 else 0),
        "cut_fn": lambda val: val <= CutConfig.DS_CAL_VISE_CUT,
        "variable_range": [0.1* i for i in range(0,11)]
    },
    
    "ODCalVisE": {
        "value_getter": lambda event, nprong:
            # return None if there's OD energy but not side ECAL energy...
            event.prong_ODVisE[nprong]/event.prong_SideECALVisE[nprong] if event.prong_SideECALVisE[nprong] > 0.1 else (1e10 if event.prong_ODVisE[nprong] > 0 else 0),
        "cut_fn": lambda val: val <= CutConfig.OD_CAL_VISE_CUT,
        "variable_range": [0.1* i for i in range(0,11)]
    },
    "HasNoVertexMismatch": {
        "cut_fn": REQUIRE_UNITY_INT,
        "variable_range": VARIABLE_RANGE_01,
    },


    "VertexTrackMultiplicity": {
        "cut_fn": lambda val: CutConfig.MIN_VERTEX_TRACK_MULTIPLICITY <=  val <= CutConfig.MAX_VERTEX_TRACK_MULTIPLICITY,
        "variable_range": list(range(0,6))
    },
    "Muon_is_not_Exiting": {
        "value_getter": lambda event, nprong=None: [(event.MasterAnaDev_hadron_isSideECAL[i], event.MasterAnaDev_hadron_isODMatch[i]) for i in range(event.n_prongs)],
        "cut_fn": lambda vals: all(not (val[0] == 1 or val[1] == 1) for val in vals),
    },

    "Muon_is_Exiting": {
        "value_getter": lambda event, nprong=None: [(event.MasterAnaDev_hadron_isSideECAL[i], event.MasterAnaDev_hadron_isODMatch[i]) for i in range(event.n_prongs)],
        "cut_fn": lambda vals: any(val[0] == 1 or val[1] == 1 for val in vals),
    },

    "Eavail": {
        "value_getter": lambda event, nprong: event.kin_cal.reco_visE,
        "cut_fn": lambda vals: vals <= CutConfig.Reco_visEcut,
    #    "variable_range": [0.4* i for i in range(0,11)]
    },
    "InverseEavail": {
        "value_getter": lambda event, nprong: event.kin_cal.reco_visE,
        "cut_fn": lambda vals: vals >= CutConfig.Reco_visEcut,
    #    "variable_range": [0.4* i for i in range(0,11)]
    },
    "EavailUpperPi0Cut": {
        "value_getter": lambda event, nprong: event.kin_cal.reco_visE,
        "cut_fn": lambda vals: vals < CutConfig.RECO_VISE_PI0_UPPERBOUND,
    #    "variable_range": [0.4* i for i in range(0,11)]
    },
    "TotalUpstream" : {
        "value_getter": lambda event,nprong: sum(event.ExtraEnergyClusters_energy[i] for i,z in enumerate(event.ExtraEnergyClusters_Z) if z < event.vtx[2]),
        "cut_fn": lambda vals: vals < CutConfig.TotalUpstream_CUT,
        "variable_range": [10*i for i in range(0,31)]
    },

    "MeanFrontdEdX": {
        "value_getter": lambda event, nprong: event.prong_dEdXMeanFrontTracker[nprong],
        "cut_fn": lambda val: 0 < val <= CutConfig.FRONT_DEDX_CUT,
        "variable_range": [0.1* i for i in range(0,51)]
    },
   "InverseMeanFrontdEdX": {
        "value_getter": lambda event, nprong: event.prong_dEdXMeanFrontTracker[nprong],
        "cut_fn": lambda val: val > CutConfig.FRONT_DEDX_CUT,
        "variable_range": [0.1* i for i in range(0,51)]
    }, 

    "NonMIPClusFrac": {
        "value_getter": lambda event, nprong: event.prong_NonMIPClusFrac[nprong],
        "cut_fn": lambda val: val > CutConfig.NONMIP_CLUS_FRAC_CUT,
        "variable_range": [0.1* i for i in range(0,11)]
    },

    "TransverseGapScore": {
        "value_getter": lambda event, nprong: event.prong_TransverseGapScore[nprong],
        "cut_fn": lambda val: val > CutConfig.TRANSVERSE_GAP_SCORE_CUT,
        "variable_range": [1.5* i for i in range(0,21)]
    },
    
    
    "DeadTime": {
        "value_getter": lambda event, nprong: event.phys_n_dead_discr_pair_upstream_prim_track_proj,
        "cut_fn": lambda val: val >= 0 and val <= 1,
        "variable_range": [0.1* i for i in range(0,11)]
    },
    
    "Afterpulsing": {
        "value_getter": lambda event, nprong: event.prong_FirstFireFraction[nprong],
        "cut_fn": lambda val: val >= CutConfig.FIRST_FIRE_FRACTION_CUT,
        "variable_range": [0.1* i for i in range(0,11)]
    },

    "InlineUpstream" : {
        "value_getter": lambda event, nprong: event.UpstreamInlineEnergy,
        "cut_fn": lambda val: val > CutConfig.INLINE_CUT,
    },

    "InlineUpstream_Reverse" : {
        "value_getter": lambda event, nprong: event.UpstreamInlineEnergy,
        "cut_fn": lambda val: val < CutConfig.INLINE_CUT,
    },

    "WeightedInline" : {
        "value_getter" : lambda event, nprong: event.UpstreamInlineEnergyWgtdPosMean,
        "cut_fn" : lambda val: val > CutConfig.INLINE_WEIGHTED_CUT,
    },

}  # CUT_CONFIGS


KINEMATICS_CUT_CONFIGS = {
    "RecoLeptonEnergy": {
        "value_getter": lambda event,nprong: event.kin_cal.reco_E_lep,
        "cut_fn": lambda val: CutConfig.ELECTRON_ENERGY_RANGE[0] <= val < CutConfig.ELECTRON_ENERGY_RANGE[1],
        "variable_range": [0.5*i for i in range(0,21)]
    },
    
    "RecoLeptonAngle": {
        "value_getter": lambda event,nprong: event.kin_cal.reco_theta_lep,
        "cut_fn": lambda val: CutConfig.ELECTRON_ANGLE_RANGE[0] <= val < CutConfig.ELECTRON_ANGLE_RANGE[1],
    },

#Nimmy modified TrueLeptonEnergy and TrueLeptonAngle for NCCoh analysis
    "TrueLeptonEnergy": {
        "value_getter": lambda event, nprong: event.mc_FSPartE[TruthTools.MostEnergeticParticle(event, 111)] / 1e3 if TruthTools.MostEnergeticParticle(event, 111) is not None else None,
        "cut_fn": lambda val: CutConfig.ELECTRON_ENERGY_RANGE[0] <= val < CutConfig.ELECTRON_ENERGY_RANGE[1] if val is not None else True,
    },
    
    "TrueLeptonAngle": {
        "value_getter":lambda event,nprong: TruthTools.FindThetaFromIndex(event,TruthTools.MostEnergeticParticle(event,111)) ,
        #"value_getter": lambda event,nprong: event.kin_cal.true_theta_lep,
        "cut_fn": lambda val: CutConfig.ELECTRON_ANGLE_RANGE[0] <= val < CutConfig.ELECTRON_ANGLE_RANGE[1] if val is not None else True,
    },

}

if CutConfig.HACK_R2:
    print("\n\n=====================================================================")
    print("WARNING: using R < 850mm and z cuts instead of ntuple fiducial volume cut...")
    print("=====================================================================\n\n")
    
    CUT_CONFIGS["HasFiducialVertex"] = {
        "value_getter": lambda event, nprong: (math.sqrt(event.vtx[0]**2 + event.vtx[1]**2), event.vtx[2]),
        "cut_fn": lambda vals: vals[0] <= 850 and vals[1] > 5990 and vals[1] < 8340,
    }

# make SelectionCut objects now

class Cuts(object):
    def __init__(self):
        self.cutmap = {}
    def __getitem__(self,key):
        if key in self.cutmap:
            return self.cutmap[key]
        elif key in CUT_CONFIGS:
            config = CUT_CONFIGS[key]
            config["name"]=key
            self.cutmap[key]=SelectionCut(**config)
            return self.cutmap[key]
        elif key in KINEMATICS_CUT_CONFIGS:
            config = KINEMATICS_CUT_CONFIGS[key]
            config["name"]=key
            self.cutmap[key]=SelectionCut(**config)
            return self.cutmap[key]
        else:
            raise KeyError("Cut {} not defined".format(key))

CUTS = Cuts()
