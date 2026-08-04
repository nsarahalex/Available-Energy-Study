"""
  Analysis cut values and the functions that represent them.
  Tune them using studies/CutTuning.py
  
   author: J. Wolcott <jwolcott@fnal.gov>
   date: December 2013

"""

############################################################################
from collections import OrderedDict
# hack the fiducial vertex cut,
HACK_R2 = False

# tuned cut values
DS_CAL_VISE_CUT = 0.2
OD_CAL_VISE_CUT = 0.05
FRONT_DEDX_CUT = 2.4  # in MeV/cm
PID_SCORE_CUT = 0.7
MIN_VERTEX_TRACK_MULTIPLICITY = 1
MAX_VERTEX_TRACK_MULTIPLICITY = 6

NONMIP_CLUS_FRAC_CUT = 0.4
TRANSVERSE_GAP_SCORE_CUT = 15
FIRST_FIRE_FRACTION_CUT = 0.25
INLINE_CUT = 10

FIDUCIAL_APOTHEM = 850
FIDUCIAL_Z_RANGE = [5980,8422]

# Kinematics cutoffs
ELECTRON_ENERGY_RANGE = [1.5, float('inf')] # in GeV
ELECTRON_ANGLE_RANGE = [0, 30] # in deg

Reco_visEcut = 0.5
RECO_VISE_PI0_UPPERBOUND = Reco_visEcut + 0.3

TotalUpstream_CUT=120
INLINE_WEIGHTED_CUT = 0.2
T_CUT = 0.03
PION_ENERGY_CUT = 1.5

############################################################################
# choose the cuts you want from cut library

SAMPLE_CUTS = {
 "Signal" : [
        "NoCut",
        "HasTracks",
        "HasNoBackExitingTracks",
        "EMLikeTrackScore",
        #quality cuts
        "DSCalVisE",
        "ODCalVisE",
        "HasNoVertexMismatch",#alex added
        "VertexTrackMultiplicity",
        "Afterpulsing",
        "DeadTime",
        #EM shower quality
        "InverseMeanFrontdEdX",
        "NonMIPClusFrac",
        "TransverseGapScore",
        #phase space
        "Vertex_Z",
        "Vertex_Apothem",
        "InlineUpstream_Reverse", #Alex added
#        "Eavail",
        "TotalUpstream",
        "Muon_is_Exiting",
    ],

 "Diffractive": [ 
        #precuts
        "NoCut",
        "HasTracks",
        "HasNoBackExitingTracks",
        "EMLikeTrackScore",
        #quality cuts
        "DSCalVisE",
        "ODCalVisE",
    	"HasNoVertexMismatch", # Added by Alex
        "VertexTrackMultiplicity",
        "Afterpulsing",
        "DeadTime",
        #EM shower quality
        "InverseMeanFrontdEdX",
        "NonMIPClusFrac",
        "TransverseGapScore",
        #phase space
    	"Vertex_Z",
        "Vertex_Apothem",
    	"InlineUpstream", #alex added
    	"WeightedInline", #alex added
#        "Eavail",
        "TotalUpstream",
        "Muon_is_Exiting",
    ],
 
 "Electron_Neutrino" : [
        "NoCut",
        "HasTracks",
        "HasNoBackExitingTracks",
        "EMLikeTrackScore",
        #quality cuts
        "DSCalVisE",
        "ODCalVisE",
	    "HasNoVertexMismatch", #Alex added
        "VertexTrackMultiplicity",
        "Afterpulsing",
        "DeadTime",
        #EM shower quality
        "MeanFrontdEdX",
        "NonMIPClusFrac",
        "TransverseGapScore",
        #phase space
        "Vertex_Z",
        "Vertex_Apothem",
    	"InlineUpstream_Reverse", # Alex Added
#        "Eavail",
        "TotalUpstream",
        "Muon_is_Exiting",
    ],

 "Pi0"  : [ # New sideband in order to try and eliminate the not ve cc event contamination in Old Pi0
        "NoCut",
        "HasTracks",
        "HasNoBackExitingTracks",
        "EMLikeTrackScore",
        #quality cuts
        "DSCalVisE",
        "ODCalVisE",
        "HasNoVertexMismatch", #Alex added
        "VertexTrackMultiplicity",
        "Afterpulsing",
        "DeadTime",
        #EM shower quality
        "InverseMeanFrontdEdX",
        "NonMIPClusFrac",
        "TransverseGapScore",
        #phase space
        "Vertex_Z",
        "Vertex_Apothem",
        "InlineUpstream_Reverse",
#        "InverseEavail",
#        "EavailUpperPi0Cut", # This is what makes this sideband different from Old Pi0
        "TotalUpstream",
        "Muon_is_not_Exiting",
   ],
 "Pi0_muonexits"  : [ # New sideband in order to try and eliminate the not ve cc event contamination in Old Pi0
        "NoCut",
        "HasTracks",
        "HasNoBackExitingTracks",
        "EMLikeTrackScore",
        #quality cuts
        "DSCalVisE",
        "ODCalVisE",
        "HasNoVertexMismatch", #Alex added
        "VertexTrackMultiplicity",
        "Afterpulsing",
        "DeadTime",
        #EM shower quality
        "InverseMeanFrontdEdX", #Alex inverted
        "NonMIPClusFrac",
        "TransverseGapScore",
        #phase space
        "Vertex_Z",
        "Vertex_Apothem",
        "InlineUpstream_Reverse",
#        "InverseEavail", #Added late in the project by Alex
#        "EavailUpperPi0Cut", # This is what makes this sideband different from Old Pi0
        "TotalUpstream",
        "Muon_is_Exiting",
   ],
   
   }

KINEMATICS_CUTS = [
    "LeptonEnergy",
    "LeptonAngle",  #nimmy added
]


