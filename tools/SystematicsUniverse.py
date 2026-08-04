"""
    SystematicsUniverse.py:
    Define systematics shift universe. 
"""

import math
import os,sys
import random
import itertools
import operator
import random
import re

import ROOT
import PlotUtils
import ctypes

from config import SystematicsConfig
from tools import KinematicsCalculator, Utilities
from collections import OrderedDict
from tools import pcweight
from tools.EventClassification import EventClassifier

OneSigmaShift = [-1.0,1.0]
M_e = 0.511 # MeV
M_mu =  105.658 #MeV
M_e_sqr = M_e**2
M_mu_sqr = M_mu**2

#Alias:
#ROOT.PythonMinervaUniverse = PlotUtils.DefaultCVUniverse

#MethodName: UpperCaseCamel
#universeShortName: lower_case_underscore


def apply_theta_bias_correction_det(
    p3_det,
    vtxX_mm: float,
    vtxY_mm: float,
    t0x: float,
    t1x: float,
    t0y: float,
    t1y: float,
    *,
    clamp_vtx: bool = True,
    vtx_min_mm: float = -1200.0,
    vtx_max_mm: float = 1200.0,
    keep_pmag: bool = True,
    max_abs_angle_rad = None,
    make_vec=None,
):
    """
    Correct direction using angular biases (projected angles):
      <dThetaX>(vtxX) = t0x + t1x*vtxX_mm
      <dThetaY>(vtxY) = t0y + t1y*vtxY_mm


    Definitions:
      thetaX = atan2(px, pz)
      thetaY = atan2(py, pz)


    After correcting thetaX/thetaY, reconstruct a UNIT direction using:
      tx = tan(thetaX_corr), ty = tan(thetaY_corr)
      u  ∝ (tx, ty, 1), then normalize.


    Returns:
      (p3_corr, thetaX_corr, thetaY_corr, theta_corr)
    where theta_corr is the 3D polar angle: atan2(sqrt(px^2+py^2), pz).
    """
    if p3_det is None:
        return None, None, None, None


    px, py, pz = float(p3_det.X()), float(p3_det.Y()), float(p3_det.Z())
    pmag = float(p3_det.R())
    if pmag <= 0:
        return p3_det, None, None, None


    if clamp_vtx:
        vtxX_mm = max(vtx_min_mm, min(vtx_max_mm, vtxX_mm))
        vtxY_mm = max(vtx_min_mm, min(vtx_max_mm, vtxY_mm))


    # Current projected angles (radians)
    thetaX = math.atan2(px, pz)
    thetaY = math.atan2(py, pz)


    # Bias models (radians)
    bx = t0x + t1x * vtxX_mm
    by = t0y + t1y * vtxY_mm


    # Apply correction (subtract mean bias)
    thetaX_corr = thetaX - bx
    thetaY_corr = thetaY - by


    # Optional safety clamp on corrected angles
    if max_abs_angle_rad is not None:
        thetaX_corr = max(-max_abs_angle_rad, min(max_abs_angle_rad, thetaX_corr))
        thetaY_corr = max(-max_abs_angle_rad, min(max_abs_angle_rad, thetaY_corr))


    # Rebuild a UNIT direction from corrected projected angles
    tx = math.tan(thetaX_corr)
    ty = math.tan(thetaY_corr)


    inv_norm = 1.0 / math.sqrt(1.0 + tx*tx + ty*ty)
    ux = tx * inv_norm
    uy = ty * inv_norm
    uz = 1.0 * inv_norm


    # 3D polar angle from corrected direction
    theta_corr = math.atan2(math.sqrt(ux*ux + uy*uy), uz)


    # Scale to momentum magnitude (or not)
    scale = pmag if keep_pmag else 1.0
    px_c, py_c, pz_c = scale * ux, scale * uy, scale * uz


    if make_vec is None:
        try:
            p3_corr = p3_det.__class__(px_c, py_c, pz_c)
        except Exception:
            raise RuntimeError("apply_theta_bias_correction_det: please pass make_vec (e.g. ROOT.Math.XYZVector)")
    else:
        p3_corr = make_vec(px_c, py_c, pz_c)


    return p3_corr, thetaX_corr, thetaY_corr, theta_corr

def apply_pmag_frac_correction_det(
    p3_det,
    vtxY_mm: float,
    a0: float,
    a1: float,
    *,
    clamp_vtx: bool = True,
    vtx_min_mm: float = -1200.0,
    vtx_max_mm: float = 1200.0,
    max_abs_frac: float = 0.2,   # safety clamp: 20% by default
    make_vec=None,
):
    """
    Correct |p| bias using a linear model in vtxY:
      <dPmagFrac>(vtxY) = a0 + a1*vtxY_mm
    where dPmagFrac = (|p|reco - |p|true)/|p|true

    We correct reco magnitude:
      |p|corr = |p|reco / (1 + bias)

    Direction is preserved.
    """
    if p3_det is None:
        return None

    pmag = p3_det.R()
    if pmag <= 0:
        return p3_det

    if clamp_vtx:
        vtxY_mm = max(vtx_min_mm, min(vtx_max_mm, vtxY_mm))
    bias = a0 + a1 * vtxY_mm  # dimensionless
    # optional clamp to avoid crazy corrections
    if max_abs_frac is not None:
        bias = max(-max_abs_frac, min(max_abs_frac, bias))

    denom = 1.0 + bias
    if denom <= 0:
        return p3_det

    scale = 1.0 / denom
    px_c = p3_det.X() * scale
    py_c = p3_det.Y() * scale
    pz_c = p3_det.Z() * scale

    if make_vec is None:
        try:
            return p3_det.__class__(px_c, py_c, pz_c)
        except Exception:
            raise RuntimeError("apply_pmag_frac_correction_det: pass make_vec (e.g. ROOT.Math.XYZVector)")
    return make_vec(px_c, py_c, pz_c)


# The base universe, define functions to be used for all universes.
class CVUniverse():
    is_pc = False
    def __init__(self, chain, nsigma = None): #nsigma is None for data because we don't shift data
        #super(CVUniverse,self).__init__(chain,0 if nsigma is None else nsigma)
        self.weight = None
        self.tuning_weight = None
        self.InitWithoutSuper(chain,nsigma)

    def InitWithoutSuper(self,chain,nsigma):
        self.weight = None
        self.tuning_weight = None
        self.nEntries = chain.GetEntries()
        self.mc = nsigma is not None
        self.chain=chain
        self.pcweighter = pcweight.MyWeighter

    # magic function that allow direct access to TBranch by Universe.TBranch, but prohibit any python magic variable being generated.
    def __getattr__(self,attrName):
        def makelist(x):
            return list(makelist(_) for _ in x) if hasattr(x, "__getitem__") else x

        if attrName == "kin_cal" or attrName == "classifier":
            #the two attrs can't be in chainwrapper 
            raise AttributeError()

        if attrName ==  "pcweighter":
            print (self.ShortName())

        # determine the dimension of leaf.
        try:
            return makelist(self.LeafGetters[attrName](attrName))
        except KeyError:
            #havn't see this function. Got to figure out how to get it.
            i = ctypes.c_int(1)
            leaf = self.chain.GetLeaf(attrName,-1)
            type = leaf.GetTypeName()
            if leaf.GetLeafCounter(i) or i.value > 1:
                dimension=1
            else:
                dimension=type.count("vector")
            # Assuming type names are Double_t,Int_t,Bool_t,vector<vector<Double_t>>, use regex to match the type
            regex="(<|^)([A-Za-z]+)(_t|>|$)"
            type = re.search(regex,type).group(2).capitalize()

            self.LeafGetters[attrName] = getattr(self, "Get{}{}".format("" if dimension==0 else ("Vec" if dimension==1 else "VecOfVec"),type))

        return makelist(self.LeafGetters[attrName](attrName))

    # return text when you print this class object. must reimplement or __getattr__ will hijack the method resolution
    def __repr__(self):
        return self.LatexName()+" Universe at sigma: "+ str(self.GetSigma())

    @property
    def n_prongs(self):
        return self.GetInt("n_prongs")

    # keep a reference to kinematicsCalulator and eventClassifier such that other function can pull info from universe
    def LoadTools(self,kinematicCalculator,eventClassifier):
        self.kin_cal = kinematicCalculator
        self.classifier = eventClassifier

    def ResetWeight(self):
        self.weight = None

#    def SetEntry(self,n_entry):
#        #go to another event, discard weight calculated.
#        self.weight = None
#        self.tuning_weight = None
#        CVUniverse.LLR = None
#        super(CVUniverse,self).SetEntry(n_entry)

    def SetLeptonType(self):
        if self.GetAnaToolName() != "MasterAnaDev" or self.HasNoBackExitingTracks:
            #print("using ElectronP3D")
            #print(self.sideband())
            self.LeptonTheta = self.ElectronTheta
            self.LeptonEnergy = self.ElectronEnergy
            self.LeptonP3D = self.ElectronP3D
            #self.LeptonP3D_det     = self.ElectronP3D_det #nimmy
            self.M_lep_sqr =  M_e_sqr
            self.GetCorrection = self.GetLeakageCorrection
            return True
        else:
            #print("using MuonP3D")
            self.LeptonTheta = self.GetThetamu
            self.LeptonEnergy  = self.GetEmu
            self.LeptonP3D = self.GetPmu
            
            #self.LeptonP3D_det     = self.MuonP3D_det #nimmy
            #self.LeptonP3D         = self.MuonP3D_beam  #nimmy
            self.M_lep_sqr =  M_mu_sqr
            self.GetCorrection = self.GetNuEFuzz
            return False

    @property
    def nsigma(self):
        return self.GetSigma() if self.mc else None

    def GetWeight(self,bkgtuning=True):
        if self.weight is not None:
            return self.weight
        if self.nsigma is None:
            self.weight = 1
        else:
            self.weight = self.GetStandardWeight()#self.weight = self.GetModelWeight() if self.is_pc else self.GetStandardWeight()
        if bkgtuning or self.nsigma is None:
            if self.tuning_weight is None:
                #print("tuning_weight=",self.pcweighter.GetWeight(self))
                self.tuning_weight = self.pcweighter.GetWeight(self)
            return self.weight *self.tuning_weight
        else:
            return self.weight

    def GetStandardWeight(self):
        weight = 1.0
        #print(self.GetFluxAndCVWeight)
        weight *= self.GetGenieWeight()
        weight *= self.GetFluxAndCVWeight()
        weight *= self.GetLowRecoil2p2hWeight()
        weight *= self.GetRPAWeight()
        weight *= self.GetMyLowQ2PiWeight()
        weight *= self.GetGeantHadronWeight() # Disable if doing closure test

        #if weight < 0: 
        #    print(weight)
        #    weight = 0.1 # No negative weights, that would be dumb

        return weight

    #def GetPCWeight(self):
    #    return 1.0

    def GetMyLowQ2PiWeight(self,channel = SystematicsConfig.LowQ2PiWeightChannel):
        if channel is None:
            return 1
        else:
            return self.GetLowQ2PiWeight(channel.upper())
            #return super(CVUniverse,self).GetLowQ2PiWeight(channel.upper())
    #def GetModelWeight(self):
        #w = pcweight.GetModelWeight(self, 'Eel',"Pi0") # (Ee, Theta, ETh), (PCElectron, PCPhoton, PCPi0)
        #print("Let's make this much more obvious",w)
        #return w'''



    #################### functions to be overide in systematics shift universes #################

    def ElectronEnergyRaw(self):
        return self.GetVecElem("prong_part_E",0,3)

    @Utilities.decorator_ReLU
    def ElectronEnergy(self):
        return self.ElectronEnergyRaw() + self.GetEMEnergyShift()# +self.GetLeakageCorrection()
    """ 
    def ElectronP3D(self):
        allp = self.GetVecOfVecDouble("prong_part_E")
        #print([allp[0][i] for i in range(4)])
        scale = self.GetEMEnergyShift()/allp[0][3] if (allp[0][3]>0) else 0
        p = ROOT.Math.XYZVector(*tuple(list(allp[0])[:3]))*(1+scale)
        r = ROOT.Math.RotationX(SystematicsConfig.BEAM_ANGLE)
        s=r(p)
        if s is None:
            print (p,r,tuple(list(allp[0])[:3]))
        return s
     
    def ElectronP3D_det(self): 
        electronp = self.GetVecOfVecDouble("prong_part_E")
        scale = self.GetEMEnergyShift()/electronp[0][3] if (electronp[0][3]>0) else 0
        p = ROOT.Math.XYZVector(*tuple(list(electronp[0])[:3]))*(1+scale) 
        return p 
    
    """
    #Implementing Quinns corrections energy and angle
    ####

    
    def ElectronP3D_det(self):
        # ---- 0) build uncorrected p(det) from branches + existing EM energy shift ----
        electronp = self.GetVecOfVecDouble("prong_part_E")
        scale = self.GetEMEnergyShift()/electronp[0][3] if (electronp[0][3] > 0) else 0.0
        p_det = ROOT.Math.XYZVector(*tuple(list(electronp[0])[:3])) * (1.0 + scale)

        # ---- 1) get vertex (mm) ----
        # If you already have self.vtx like event.vtx, use it:
        vx = float(self.vtx[0])
        vy = float(self.vtx[1])

        # If you *don’t* have self.vtx, replace the two lines above with however you access vtx:
        # vtx = self.GetVecDouble("vtx")  # example
        # vx, vy = float(vtx[0]), float(vtx[1])

        make_vec = ROOT.Math.XYZVector

        # ---- 2) apply direction correction (keep |p|) ----
        p_det_corr, thetaX_corr, thetaY_corr, theta_corr = apply_theta_bias_correction_det(
            p_det,
            vx, vy,
            # # nu+e fit parameters
            # t0x=-0.0006826, t1x=1.349e-05,
            # t0y=0.001163,   t1y=1.581e-05,
            # CCnue fit parameters
            #t0x=0.0001096,  t1x=8.982e-06,
            #t0y=0.0004818,  t1y=1.563e-05,

            # NEW p8 coefficients
            t0x=0.000486, t1x=1.392e-05,
            t0y=0.0008169,  t1y=1.969e-05,
            clamp_vtx=True,
            vtx_min_mm=-1200.0,
            vtx_max_mm=1200.0,
            keep_pmag=True,
            make_vec=make_vec,
        )
        """
        p_det_corr = apply_pmag_frac_correction_det(
            p_det_corr,
            vy,
            # # nu+e fit parameters
            # a0=4.441e-05, a1=9.729e-05,
            # CCnue fit parameters
            a0=0.009994, a1=8.422e-05,
            make_vec=make_vec
        )
        """
        return p_det_corr
    
    def ElectronP3D_det_noEMshift(self):
        # Build unshifted p(det) from branches (NO EM energy shift scaling here)
        electronp = self.GetVecOfVecDouble("prong_part_E")
        p_det = ROOT.Math.XYZVector(*tuple(list(electronp[0])[:3]))

        vx = float(self.vtx[0])
        vy = float(self.vtx[1])

        make_vec = ROOT.Math.XYZVector

        # direction correction (keep |p|)
        p_det_corr, _, _, _ = apply_theta_bias_correction_det(
            p_det,
            vx, vy,
            #t0x=-0.0006826, t1x=1.349e-05,
            #t0y=0.001163,   t1y=1.581e-05,

            # NEW p8 coefficients
            t0x=0.000486, t1x=1.392e-05,
            t0y=0.0008169,  t1y=1.969e-05,
            
            clamp_vtx=True,
            vtx_min_mm=-1200.0,
            vtx_max_mm=1200.0,
            keep_pmag=True,
            make_vec=make_vec,
        )
        """
        # magnitude correction
        p_det_corr = apply_pmag_frac_correction_det(
            p_det_corr,
            vy,
            a0=4.441e-05, a1=9.729e-05,
            make_vec=make_vec
        )
        """
        return p_det_corr

    def ElectronP3D(self):
        # corrected det-coordinate momentum (XYZqVector)
        p_det_corr = self.ElectronP3D_det()

        r = ROOT.Math.RotationX(SystematicsConfig.BEAM_ANGLE)
        p_beam = r(p_det_corr)

        if p_beam is None:
            print(p_det_corr, r)

        return p_beam
    """
    def MuonP3D_beam(self):
         
         #Reco muon 3-momentum (px,py,pz) in BEAM coordinates, MeV.

         #This matches the components used in MuonFunctions.h:GetPmu_nominal()
         #via: GetAnaToolName() + "_leptonE".
         
         lepton_branch = self.GetAnaToolName() + "_leptonE"
         px = self.GetVecElem(lepton_branch, 0)
         py = self.GetVecElem(lepton_branch, 1)
         pz = self.GetVecElem(lepton_branch, 2)
         return ROOT.Math.XYZVector(px, py, pz)
    
    def MuonP3D_det(self):
        
        #Muon 3-momentum rotated into the same DET coordinate convention
        #used by ElectronP3D() (RotationX(-BEAM_ANGLE)).
        
        p = self.MuonP3D_beam()  #nimmy
        r = ROOT.Math.RotationX(-SystematicsConfig.BEAM_ANGLE)
        return r(p)
         #nimmy
    
    #######
           
    def ElectronEnergy(self):
        # Use corrected det momentum (or beam — magnitude is the same either way)
        p = self.ElectronP3D_det().R()   # |p| from corrected momentum
        return math.sqrt(p*p + M_e_sqr)
    
    def ElectronEnergyRaw(self):
        p = self.ElectronP3D_det_noEMshift().R()   # |p| from corrected momentum
        return math.sqrt(p*p + M_e_sqr)
    """
    ##########
    # Until Quinn's correction 
    #################
    
    def ElectronTheta(self):
        #print("Theta=",self.ElectronP3D().Theta())
        return self.ElectronP3D().Theta()

    def ConeInsideE(self): 
        e = self.GetVecElem("prong_TrimmedCaloEnergy",0)/1e3
        psi = self.GetVecElem("Psi",0)
        #print e, 'inside', psi, 'psi'
        return e*psi

    def ConeOutsideE(self):
        localVec = list(self.GetVecDouble("ExtraEnergy"))
        e = sum(localVec)
	#print e, 'out'
        return e

    @staticmethod
    def Scale4VectorMomentum(vet,scale):
        return vet

    def PrimaryProtonScore(self):
        score = self.MasterAnaDev_proton_score 
        return score if score>=0 else -1

    def PrimaryProtonTheta(self):
        theta = self.MasterAnaDev_proton_theta
        return math.degrees(theta) if theta>=0 else -1

    @property
    def UpstreamInlineEnergy(self):
        #print("here")
        uie = self.GetDouble("UpstreamInlineEnergy")
        #print(uie)
        vtx = 0
        #vtx = sum(self.GetVecElem("Bined_UIE",i) for i in range(2))
        #vtx = self.GetDouble("recoil_energy_nonmuon_vtx50mm")
        return max(0,uie-vtx)

    # =============== collcetion of all recoil energy stuff.========
    #def GetEAvail(self):
    #
    #    if self.GetAnaToolName() == "MasterAnaDev":
    #        return self.blob_recoil_E_tracker+self.blob_recoil_E_ecal
    #    else:
    #       return self.recoile_passive_tracker+self.recoile_passive_ecal
    
    def GetEAvail(self):
        if self.GetAnaToolName() == "MasterAnaDev":
            idx = [i for i in range(len(self.MasterAnaDev_hadron_isSideECAL))if self.MasterAnaDev_hadron_isSideECAL[i] == 1 and self.MasterAnaDev_hadron_isODMatch[i] == 1]
            if idx:
                energy_tracker = sum(self.part_response_container_total_recoil_passive_primaryHadrons_tracker[i] for i in idx)
                energy_ecal = sum(self.part_response_container_total_recoil_passive_primaryHadrons_ecal[i] for i in idx)
                total_energy = energy_tracker + energy_ecal
                FinalE = self.blob_recoil_E_tracker+self.blob_recoil_E_ecal - total_energy
                return self.blob_recoil_E_tracker+self.blob_recoil_E_ecal - total_energy
            else:
                return self.blob_recoil_E_tracker+self.blob_recoil_E_ecal
        else:
            return self.recoile_passive_tracker+self.recoile_passive_ecal

    #def GetEAvail(self):
    #    if self.GetAnaToolName() == "MasterAnaDev":
    #        idx = [i for i in range(len(self.MasterAnaDev_hadron_isSideECAL))if self.MasterAnaDev_hadron_isSideECAL[i] == 1 and self.MasterAnaDev_hadron_isODMatch[i] == 1]
    #        if idx:
    #            energy_tracker = sum(self.part_response_container_total_recoil_passive_primaryHadrons_tracker[i] for i in idx)
    #            energy_ecal = sum(self.part_response_container_total_recoil_passive_primaryHadrons_ecal[i] for i in idx)
    #            total_energy = energy_tracker + energy_ecal
    #            FinalE = self.blob_recoil_E_tracker+self.blob_recoil_E_ecal - total_energy
    #            return self.blob_recoil_E_tracker+self.blob_recoil_E_ecal - total_energy
    #        else:
    #            return self.blob_recoil_E_tracker+self.blob_recoil_E_ecal
    #    else:
    #        return self.recoile_passive_tracker+self.recoile_passive_ecal



    def GetNuEFuzz(self):
        try:
            fuzz = self.blob_nuefuzz_E_tracker+self.blob_nuefuzz_E_ecal
        except:
            fuzz = 0
        #return 0
        return max(0,fuzz) * SystematicsConfig.AVAILABLE_E_CORRECTION


    def GetLeakageCorrection(self):
        return SystematicsConfig.LEAKAGE_CORRECTION(self.ElectronEnergyRaw()) + (SystematicsConfig.LEAKAGE_BIAS if self.nsigma is None else 0)

    def Pi0_Additional_Leakage(self):
        return random.uniform(0,20) if self.mc and (self.mc_intType == 4 or (self.mc_current==2 and self.mc_intType==10)) else 0

    # A function wrapper that maps negative values to zero
    # returning MeV
    @Utilities.decorator_ReLU
    def AvailableEnergy(self):
        return self.GetEAvail()*SystematicsConfig.AVAILABLE_E_CORRECTION - self.GetCorrection()

    @Utilities.decorator_ReLU
    def RecoilEnergy(self):
        result = None
        if self.GetAnaToolName() == "MasterAnaDev":
            result = sum(self.__getattr__("blob_recoil_E_{}".format(i)) for i in ["tracker","ecal","hcal","od","nucl"])
        else:
            result = sum(self.__getattr__("recoile_passive_{}".format(i)) for i in ["tracker","ecal","hcal","odclus","nucl"])
        return result - self.GetCorrection()

    def GetFuzzCorrection(self):
        return 0

    def GetEMEnergyShift(self):
        return self.prong_ECALCalibE[0]*SystematicsConfig.EM_ENERGY_SCALE_SHIFT_ECAL if self.nsigma is None else 0

    def dedxDelta(self):
        dedx = self.GetVecDouble("dEdXs")
        dedx_dz  = self.GetVecDouble("dEdXs_dz")
        dedx_proj  = self.GetVecDouble("dEdXs_proj")
        total = 0
        outer = 0
        if dedx.size() == 0:
            return 0.9999
        for i in range(0,dedx.size()):
            if dedx_proj[i]>400:
                outer+=dedx[i]
            total+=dedx[i]
        return outer/total 

class CVSystematicUniverse(ROOT.PythonMinervaUniverse, CVUniverse):
    def __init__(self,chain,nsigma):
        #self.weight = None
        #self.tuning_weight = None
        super(CVSystematicUniverse,self).__init__(chain,0 if nsigma is None else nsigma)
        super(ROOT.PythonMinervaUniverse,self).InitWithoutSuper(chain, 1 if nsigma is not None else None)

    def SetEntry(self,n_entry):
        #go to another event, discard weight calculated.
        self.weight = None
        self.tuning_weight = None
        CVUniverse.LLR = None
        super(CVSystematicUniverse,self).SetEntry(n_entry)

    def __repr__(self):
        return self.LatexName()+" Universe at sigma: "+ str(self.GetSigma())

# The order of inheritance decide the method resolution order, thus PlotUtils.XXXXUniverse must be the first.
class FluxUniverse( ROOT.PlotUtils.FluxUniverse(ROOT.PythonMinervaUniverse),CVUniverse):

    def __init__(self,chain,universe_number):
        super(FluxUniverse,self).__init__(chain,1,universe_number)
        super(ROOT.PlotUtils.FluxUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,1)

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [FluxUniverse(chain,  i ) for i in range(0,SystematicsConfig.NUM_FLUX_UNIVERSE)]

class GenieUniverse(ROOT.PlotUtils.GenieUniverse(ROOT.PythonMinervaUniverse), CVUniverse):
    def __init__(self,chain,nsigma,universe_name):
        super(GenieUniverse,self).__init__(chain,nsigma,universe_name)
        super(ROOT.PlotUtils.GenieUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [GenieUniverse(chain,i,j) for j in SystematicsConfig.GENIE_UNIVERSES for i in OneSigmaShift]

class GenieRvx1piUniverse(ROOT.PlotUtils.GenieRvx1piUniverse(ROOT.PythonMinervaUniverse),CVUniverse):
    def __init__(self,chain,nsigma,universe_name):
        super(GenieRvx1piUniverse,self).__init__(chain,nsigma,universe_name)
        super(ROOT.PlotUtils.GenieRvx1piUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [GenieRvx1piUniverse(chain,i,j) for j in ["Rvn1pi","Rvp1pi"] for i in OneSigmaShift]

class GenieFaCCQEUniverse(ROOT.PlotUtils.GenieFaCCQEUniverse(ROOT.PythonMinervaUniverse),CVUniverse):
    def __init__(self,chain,nsigma,universe_number):
        super(GenieFaCCQEUniverse,self).__init__(chain,nsigma,universe_number)
        super(ROOT.PlotUtils.GenieFaCCQEUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        if ROOT.PythonMinervaUniverse.UseZExpansionFaReweight():
            return [GenieFaCCQEUniverse(chain,1.0,i) for i in range(0,SystematicsConfig.NumZExpansionUniverses)]
        else:
            return [GenieFaCCQEUniverse(chain,i,-1) for i in OneSigmaShift]

class GenieNormCCResUniverse(ROOT.PlotUtils.GenieNormCCResUniverse(ROOT.PythonMinervaUniverse),CVUniverse):
    def __init__(self,chain,nsigma):
        super(GenieNormCCResUniverse,self).__init__(chain,nsigma)
        super(ROOT.PlotUtils.GenieNormCCResUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [GenieNormCCResUniverse(chain,i) for i in OneSigmaShift]

class GenieMaResUniverse(ROOT.PlotUtils.GenieMaResUniverse(ROOT.PythonMinervaUniverse),CVUniverse):
    def __init__(self,chain,nsigma):
        super(GenieMaResUniverse,self).__init__(chain,nsigma)
        super(ROOT.PlotUtils.GenieMaResUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [GenieMaResUniverse(chain,i) for i in OneSigmaShift]

class GenieMvResUniverse(ROOT.PlotUtils.GenieMvResUniverse(ROOT.PythonMinervaUniverse),CVUniverse):
    def __init__(self,chain,nsigma):
        super(GenieMvResUniverse,self).__init__(chain,nsigma)
        super(ROOT.PlotUtils.GenieMvResUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [GenieMvResUniverse(chain,i) for i in OneSigmaShift]

# I don't think nu_e analysis need minos shift
# class MinosUniverse(ROOT.PlotUtils.GenieUniverse(ROOT.PythonMinervaUniverse), CVUniverse, object):

class Universe2p2h(ROOT.PlotUtils.Universe2p2h(ROOT.PythonMinervaUniverse), CVUniverse):
    def __init__(self,chain,universe_number):
        super(Universe2p2h,self).__init__(chain,1,universe_number)
        super(ROOT.PlotUtils.Universe2p2h(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,1)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [Universe2p2h(chain, i) for i in SystematicsConfig.UNIVERSES_2P2H]

class RPAUniverse(ROOT.PlotUtils.RPAUniverse(ROOT.PythonMinervaUniverse), CVUniverse):

    def __init__(self,chain, universe_number,q2_region):
        super(RPAUniverse,self).__init__(chain,1,universe_number,q2_region)
        super(ROOT.PlotUtils.RPAUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain, 1)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [RPAUniverse(chain, i,j) for j in SystematicsConfig.RPA_UNIVERSES for i in SystematicsConfig.RPA_UNIVERSES[j] ]

class ResponseUniverse(ROOT.PlotUtils.ResponseUniverse(ROOT.PythonMinervaUniverse), CVUniverse):
    def __init__(self,chain,nsigma,name):
        super(ResponseUniverse,self).__init__(chain,nsigma,name)
        super(ROOT.PlotUtils.ResponseUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,1)
        self.re = "^blob_.*_E_(tracker|ecal|od|nucl|hcal)$"


    def __getattr__(self,attrName):
        if re.match(self.re,attrName) is None:
            return super(ResponseUniverse,self).__getattr__(attrName)
        else:
            r = super(ResponseUniverse,self).__getattr__(attrName)
            shift = super(ResponseUniverse,self).__getattr__("{}_{}".format(attrName,self.m_name))* self.m_frac_unc
            return r+self.nsigma*shift


    def RecoilClustersCalorimetry(self,splined):
        return super(ResponseUniverse,self).RecoilClustersCalorimetry(splined)+self.GetRecoilShift()

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [ResponseUniverse(chain,i,j) for j in SystematicsConfig.RESPONSE_BRANCHES for i in OneSigmaShift]

class LowQ2PionUniverse(ROOT.PlotUtils.LowQ2PionUniverse(ROOT.PythonMinervaUniverse),CVUniverse):
    def __init__(self,chain,nsigma,channel):
        super(LowQ2PionUniverse,self).__init__(chain,nsigma)
        super(ROOT.PlotUtils.LowQ2PionUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)
        self.channel = channel.upper() if channel is not None else None

    def GetMyLowQ2PiWeight(self):
        if self.nsigma == 0 or self.channel is None:
            return 1
        else :
            return super(LowQ2PionUniverse,self).GetLowQ2PiWeight(self.channel)

    @staticmethod
    def GetSystematicsUniverses(chain):
        cvshifts = [LowQ2PionUniverse(chain,i,SystematicsConfig.LowQ2PiWeightChannel) for i in OneSigmaShift] if SystematicsConfig.LowQ2PiWeightChannel is not None else []
        return cvshifts

class LowQ2PionUniverseAlt(CVUniverse):
    def __init__(self,chain,channel):
        super(LowQ2PionUniverseAlt,self).__init__(chain, 0)
        self.channel = channel

    def ShortName(self):
        return "LowQ2Pi_{}".format(self.channel)

    def LatexName(self):
        return "Low Q2 Pion Suppression Channel {}".format(self.channel)

    def GetMyLowQ2PiWeight(self):
        return super(LowQ2PionUniverseAlt,self).GetMyLowQ2PiWeight(self.channel)

    def IsVerticalOnly(self):
        return True

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [LowQ2PionUniverseAlt(chain,i) for i in SystematicsConfig.LowQ2PiWeightSysChannel]

#muon universe is not needed for nu_e analysis, so I commented it out.
#class MuonUniverseMinerva(ROOT.PlotUtils.MuonUniverseMinerva(ROOT.PythonMinervaUniverse),CVUniverse):
    


#class MuonUniverseMinos(ROOT.PlotUtils.MuonUniverseMinos(ROOT.PythonMinervaUniverse),CVUniverse):
    

###########################################################################
class ElectronEnergyShiftUniverse(CVSystematicUniverse):
    def __init__(self,chain, nsigma,region):
        super(ElectronEnergyShiftUniverse,self).__init__(chain, nsigma)
        self.region = region

    def GetEMEnergyShift(self):
        return self.nsigma*SystematicsConfig.EM_ENERGY_SCALE_UNCERTAINTY[self.region]*self.GetVecElem("prong_"+self.region+"CalibE",0)

    def ShortName(self):
        return "elE_"+self.region

    def LatexName(self):
        return "EM Energy Scale in "+ self.region

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [ElectronEnergyShiftUniverse(chain, i,region) for region in SystematicsConfig.EM_ENERGY_SCALE_UNCERTAINTY for i in OneSigmaShift]


###########################################################################
class ElectronAngleShiftUniverse(CVSystematicUniverse):
    def __init__(self,chain, nsigma):
        super(ElectronAngleShiftUniverse,self).__init__(chain, nsigma)
        self.axis_angle = random.random()*math.pi
        self.shift_angle = random.gauss(0,self.nsigma*SystematicsConfig.ELECTRON_ANGLE_UNCERTAINTY)

    def ShortName(self):
        return "eltheta"

    def LatexName(self):
        return "Election Candidate Angle"

    def ElectronP3D(self):
        p = super(ElectronAngleShiftUniverse,self).ElectronP3D()
        unit_3_vector = p/p.R()
        normal_vector1 = p.Cross(ROOT.Math.XYZVector(1.0,0,0))
        if normal_vector1.R() != 0:
            normal_vector1 *= 1.0/normal_vector1.R()
        r1 = ROOT.Math.AxisAngle(unit_3_vector,self.axis_angle)
        rotation_axis = r1(normal_vector1)
        r2 = ROOT.Math.AxisAngle(rotation_axis,self.shift_angle)
        return r2(p)

    def ElectronTheta2(self):
        theta = super(ElectronAngleShiftUniverse,self).ElectronTheta()
        return theta+self.shift_angle

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [ElectronAngleShiftUniverse(chain,  1) for i in range(SystematicsConfig.NUM_UNIVERSE)]


###########################################################################
class ElectronEnergyScaleUniverse(CVSystematicUniverse):
    def __init__(self, chain, nsigma):
        super(ElectronEnergyScaleUniverse, self).__init__(chain, nsigma)

    def _scale_factor(self):
        return 1.0 + self.nsigma * SystematicsConfig.ELECTRON_ENERGY_SCALE

    def ElectronP3D_det(self):
        """
        Apply a global ±1σ electron energy/momentum scale shift
        to the corrected detector-coordinate electron momentum.

        This makes ElectronEnergy(), ElectronP3D(), and EN4 all see
        the same shifted reconstructed lepton energy.
        """
        p = super(ElectronEnergyScaleUniverse, self).ElectronP3D_det()
        return p * self._scale_factor()

    def ElectronP3D_det_noEMshift(self):
        """
        Apply the same global scale to the no-EM-shift momentum used by
        ElectronEnergyRaw() and leakage-related correction paths.
        """
        p = super(ElectronEnergyScaleUniverse, self).ElectronP3D_det_noEMshift()
        return p * self._scale_factor()

    def ShortName(self):
        return "electron_scale"

    def LatexName(self):
        return "Electron Energy Scale"

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [ElectronEnergyScaleUniverse(chain, i) for i in OneSigmaShift]

#This one always failed in p4, so I commented it out.
#class BirksShiftUniverse(CVSystematicUniverse):
#    def __init__(self,chain, nsigma):
#        super(BirksShiftUniverse,self).__init__(chain, nsigma)

#    @property
#    def prong_part_score(self):
#        return self.prong_part_score_BirkUP if self.nsigma>0 else self.prong_part_score_BirkDOWN

#    @property
#    def prong_dEdXMeanFrontTracker(self):
#        return self.prong_dEdXMeanFrontTracker_BirkUP if self.nsigma>0 else self.prong_dEdXMeanFrontTracker_BirkDOWN

#    @property
#    def prong_NonMIPClusFrac(self):
#        return self.prong_NonMIPClusFrac_BirkUP if self.nsigma>0 else self.prong_NonMIPClusFrac_BirkDOWN

#    def ShortName(self):
#        return "birks"

#    def LatexName(self):
#        return "Birk's Constant"

#    @staticmethod
#    def GetSystematicsUniverses(chain ):
#        return [BirksShiftUniverse(chain, i) for i in OneSigmaShift]

###########################################################################

class BeamAngleShiftUniverse(CVSystematicUniverse):
    def __init__(self,chain, nsigma, x):
        super(BeamAngleShiftUniverse,self).__init__(chain, nsigma)
        self.rotation =  ROOT.Math.RotationX(SystematicsConfig.BEAM_XANGLE_UNCERTAINTY*nsigma) if x else ROOT.Math.RotationY(SystematicsConfig.BEAM_YANGLE_UNCERTAINTY*nsigma)

    def ShortName(self):
        return "beam_angle"

    def LatexName(self):
        return "Beam Angle"

    def ElectronP3D(self):
        p = super(BeamAngleShiftUniverse,self).ElectronP3D()
        return self.rotation(p)

    @staticmethod
    def GetSystematicsUniverses(chain ):
        return [BeamAngleShiftUniverse(chain, i, j) for j in [True,False] for i in OneSigmaShift]


class GeantHadronUniverse(ROOT.PlotUtils.GeantHadronUniverse(ROOT.PythonMinervaUniverse), CVUniverse):
   def __init__(self,chain,nsigma,pdg):
       super(GeantHadronUniverse,self).__init__(chain,nsigma,pdg)
       super(ROOT.PlotUtils.GeantHadronUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)

   @staticmethod
   def GetSystematicsUniverses(chain):
       return [GeantHadronUniverse(chain,i,j) for j in SystematicsConfig.GEANT_PARTICLES for i in OneSigmaShift]

class TargetMassUniverse(ROOT.PlotUtils.TargetMassScintillatorUniverse(ROOT.PythonMinervaUniverse),CVUniverse):
    def __init__(self,chain,nsigma):
        super(TargetMassUniverse,self).__init__(chain,nsigma)
        super(ROOT.PlotUtils.TargetMassScintillatorUniverse(ROOT.PythonMinervaUniverse),self).InitWithoutSuper(chain,nsigma)

    def GetStandardWeight(self):
        weight = super(TargetMassUniverse,self).GetStandardWeight()
        weight*= self.GetWeightRatioToCV()
        return weight
    

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [TargetMassUniverse(chain, i) for i in OneSigmaShift]

class MKModelUniverse(CVSystematicUniverse):
    def __init__(self,chain,nsigma):
        super(MKModelUniverse,self).__init__(chain,nsigma)
        self.reweighter = ROOT.PlotUtils.MKReweighter(ROOT.PythonMinervaUniverse,ROOT.PlotUtils.detail.empty)()

    def IsVerticalOnly(self):
        return True

    def GetStandardWeight(self):
        weight = super(MKModelUniverse,self).GetStandardWeight()
        weight*= self.reweighter.GetWeight(self,ROOT.PlotUtils.detail.empty())
        return weight

    def ShortName(self):
        return "MK_model"

    def LatexName(self):
        return "MK Model"

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [MKModelUniverse(chain,1)]


class FSIWeightUniverse(CVSystematicUniverse):
    def __init__(self,chain,nsigma,iweight):
        super(FSIWeightUniverse,self).__init__(chain,nsigma)
        self.reweighter = ROOT.PlotUtils.FSIReweighter(ROOT.PythonMinervaUniverse,ROOT.PlotUtils.detail.empty)((iweight+1)//2,(iweight+1)%2)

    def IsVerticalOnly(self):
        return True

    def GetStandardWeight(self):
        weight = super(FSIWeightUniverse,self).GetStandardWeight()
        weight*= self.reweighter.GetWeight(self,ROOT.PlotUtils.detail.empty())
        return weight

    def ShortName(self):
        return "fsi_weight"

    def LatexName(self):
        return "FSI weight"

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [FSIWeightUniverse(chain,1,i) for i in range(3)]

class SusaValenciaUniverse(CVSystematicUniverse):
    def __init__(self,chain,nsigma):
        super(SusaValenciaUniverse,self).__init__(chain,nsigma)
        self.reweighter = ROOT.PlotUtils.SuSAFromValencia2p2hReweighter(ROOT.PythonMinervaUniverse,ROOT.PlotUtils.detail.empty)()

    def IsVerticalOnly(self):
        return True

    def GetLowRecoil2p2hWeight(self):
        return 1.0

    def GetRPAWeight(self):
        return 1.0

    def ShortName(self):
        return "SuSA_Valencia_Weight"

    def LatexName(self):
        return "SuSA Valencia Weight"

    def GetStandardWeight(self):
        weight = super(SusaValenciaUniverse,self).GetStandardWeight()
        weight*= self.reweighter.GetWeight(self,ROOT.PlotUtils.detail.empty())
        return weight

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [SusaValenciaUniverse(chain,1)]

class LeakageUniverse(CVSystematicUniverse):
    def __init__(self,chain,nsigma):
        super(LeakageUniverse,self).__init__(chain,nsigma)

    def GetLeakageCorrection(self):
        return super(LeakageUniverse,self).GetLeakageCorrection() + ( self.nsigma*SystematicsConfig.LEAKAGE_SYSTEMATICS if abs(self.mc_primaryLepton) ==11 else 0)

    def ShortName(self):
        return "Leakage_Uncertainty"

    def LatexName(self):
        return "Leakage Unvertainty"

    @staticmethod
    def GetSystematicsUniverses(chain):
        return [LeakageUniverse(chain,i) for i in OneSigmaShift]
    
#This analysis donot have a background tune
#class BkgTuneUniverse(CVSystematicUniverse):
    

def GetAllSystematicsUniverses(chain,is_data,is_pc =False,exclude=None,playlist=None):
    #use list because I want to control the order, process cv first, then vertical shifts, then lateral shifts
    universes = []
    CVUniverse.is_pc = is_pc
    CVUniverse.LeafGetters= {}
    if is_data:
        #data has only cv universe
        universes.append(CVSystematicUniverse(chain, None))
    else:
        #append cv universe
        universes.append(CVSystematicUniverse(chain,0))
        #Set Playlist, only MC cares about playlist
        if playlist is None:
            #attempt guess playlist from the chain
            playlist = Utilities.PlaylistLookup(chain.GetValue("mc_run",0))
        if not is_pc:
            CVSystematicUniverse.SetPlaylist(playlist)
            #Set NuE constraint
            CVSystematicUniverse.SetNuEConstraint(SystematicsConfig.USE_NUE_CONSTRAINT)
        else:
            CVSystematicUniverse.SetPlaylist("dummy")
            CVSystematicUniverse.SetNuEConstraint(False)

        #Set nu_type
        CVSystematicUniverse.SetAnalysisNuPDG(SystematicsConfig.AnaNuPDG)

        #Set NonResPi weight
        CVSystematicUniverse.SetNonResPiReweight(True)
        CVSystematicUniverse.SetDeuteriumGeniePiTune(False)
        CVSystematicUniverse.SetZExpansionFaReweight(bool(SystematicsConfig.NumZExpansionUniverses))
        CVSystematicUniverse.SetNFluxUniverses(SystematicsConfig.NUM_FLUX_UNIVERSE)
        CVSystematicUniverse.RPAMaterials(True)
        if chain.GetTree().GetName() == "Truth":
            CVSystematicUniverse.SetTruth(True)
                 
#         Start commented section for systematics
        if exclude is None or "all" not in exclude:

#           Vertical shift first to skip some cut calculation
#           Flux universe
            universes.extend(FluxUniverse.GetSystematicsUniverses(chain ))
#
#           Genie universe
            universes.extend(GenieUniverse.GetSystematicsUniverses(chain ))
            universes.extend(GenieRvx1piUniverse.GetSystematicsUniverses(chain ))
            universes.extend(GenieFaCCQEUniverse.GetSystematicsUniverses(chain ))
            universes.extend(GenieMaResUniverse.GetSystematicsUniverses(chain ))
            universes.extend(GenieMvResUniverse.GetSystematicsUniverses(chain ))
            universes.extend(GenieNormCCResUniverse.GetSystematicsUniverses(chain ))

#           2p2h universes
            universes.extend(Universe2p2h.GetSystematicsUniverses(chain ))
#
#           RPA universe:
            universes.extend(RPAUniverse.GetSystematicsUniverses(chain ))
#
#           LowQ2PionUniverse
            universes.extend(LowQ2PionUniverse.GetSystematicsUniverses(chain))
#           universes.extend(LowQ2PionUniverseAlt.GetSystematicsUniverses(chain ))

#           birk shift universe
#            universes.extend(BirksShiftUniverse.GetSystematicsUniverses(chain ))

#           MKModelUniverse
            universes.extend(MKModelUniverse.GetSystematicsUniverses(chain ))

#           FSIWeighUniverse
            universes.extend(FSIWeightUniverse.GetSystematicsUniverses(chain ))

#           SuSAValenciaUniverse
            universes.extend(SusaValenciaUniverse.GetSystematicsUniverses(chain ))

#           hadron reweight shifting universe
            universes.extend(GeantHadronUniverse.GetSystematicsUniverses(chain ))

#           bkgtune universe
#            universes.extend(BkgTuneUniverse.GetSystematicsUniverses(chain ))

#           target mass universe
            universes.extend(TargetMassUniverse.GetSystematicsUniverses(chain ))

#           Lateral Universes:
#           Electron momentum universe
            universes.extend(ElectronEnergyShiftUniverse.GetSystematicsUniverses(chain ))
#           Electron angle universe
            universes.extend(ElectronAngleShiftUniverse.GetSystematicsUniverses(chain ))
            #Electron energy scale universe
            universes.extend(ElectronEnergyScaleUniverse.GetSystematicsUniverses(chain))
#
#           beam angle shift universe
            universes.extend(BeamAngleShiftUniverse.GetSystematicsUniverses(chain ))
#           particle response shift universe
            universes.extend(ResponseUniverse.GetSystematicsUniverses(chain ))
#           leakage universe
            universes.extend(LeakageUniverse.GetSystematicsUniverses(chain ))
            
#   End commented section for systematics
#    Group universes in dict.
    univ_dict = OrderedDict()
    for univ in universes:
        univ_dict.setdefault(univ.ShortName(), []).append(univ)
    if exclude is not None and len(univ_dict)>1:
        for i in exclude:
            if i in univ_dict:
                del univ_dict[i]

    if exclude is not None and "lateral" in exclude:
        for i,v in univ_dict.items():
            if len(v)>1 and not v[0].IsVerticalOnly:
                del univ_dict[i]

    return univ_dict

#code for testing new cv universe.

if __name__ == "__main__":
    import ROOT
    import PlotUtils
    import tools
    from tools import Utilities
    from tools import pcweight
    from tools.KinematicsCalculator import KinematicsCalculator
    from tools.EventClassification import EventClassifier
    
    #path = "/minerva/data/users/hsu/merged_files/merged-1558038217.root"
    #path = "/pnfs/minerva/persistent/users/jyhan/NuECCQE/v21r1p1_recoilE_final/mcme1A/grid/central_value/minerva/ana/v21r1p1/00/11/00/17/SIM_minerva_00110017_Subruns_0325_NuECCQE_Ana_Tuple_v21r1p1.root"
    path = "/pnfs/minerva/persistent/DataPreservation/p4/FullDetector/Merged_mc_ana_me1A_DualVertex_p4/MasterAnaDev_mc_AnaTuple_run00110000_Playlist.root"

    chain = ROOT.TChain("MasterAnaDev")
    chainWrapper = PlotUtils.ChainWrapper("MasterAnaDev")
    chainWrapper.Add(path)
    chainWrapper.GetValue("prong_part_score", 0)   # warm-up read, see note (1) below

    univ_dict = GetAllSystematicsUniverses(chainWrapper, is_data=False)
    cv = univ_dict["cv"][0] if "cv" in univ_dict else list(univ_dict.values())[0][0]

    kin_cal = KinematicsCalculator()      
    classifier = EventClassifier() 

    for name, univ_list in univ_dict.items():
        for univ in univ_list:
            univ.LoadTools(kin_cal, classifier)

    entry = 6
    for name, univ_list in univ_dict.items():
        for univ in univ_list:
            univ.SetEntry(entry)
            classifier.Classify(univ)
            cv.SetEntry(entry)
            classifier.Classify(cv)
            w_shift = univ.GetWeight()
            w_cv = cv.GetWeight()
            e_shift = univ.ElectronEnergy()
            e_cv = cv.ElectronEnergy()
            ratio = w_shift / w_cv if w_cv != 0 else float("nan")   # note (2)
            print(f"{name:25s} nsigma={univ.nsigma!s:>6} "
                  f"weight_ratio={ratio:.4f} "
                  f"dE={e_shift - e_cv:+.3f} MeV")
            
#    chainWrapper = PlotUtils.ChainWrapper("MasterAnaDev")
#    chain.Add(path)
#    chainWrapper.Add(path)
#    chainWrapper.GetValue("prong_part_score",0)
#    univs = GetAllSystematicsUniverses(chainWrapper,False)
#    for i in range(0,1):
#        univ = univs["Genie"][0]
#        univ.SetEntry(i)
#        chain.GetEntry(i)
#        print(univ.GetWeight())
#        #print univ.GetVecElem("prong_part_E",0,3)
#        e =  univ.GetVecOfVecDouble("prong_part_E")
#        print(e[0].size())
#        print(e[0][0],e[0][1],e[0][2])
#        print(chainWrapper.GetValue("prong_part_E",i,0))
#        print(chain.prong_part_E[0][0],chain.prong_part_E[0][1],chain.prong_part_E[0][2])
#        univ2 = univs["Flux"][0]
#        univ2.SetEntry(i)
#        print(univ.UseNuEConstraint())
#        print(univ2.UseNuEConstraint())
#        print(univ2.GetWeight())
#        print(univ.mc_FSPartPDG)
#        #for _ in univs["eltheta"]:
#        #    print _.shift_angle


#    #hist = PlotUtils.HistWrapper(ROOT.PythonMinervaUniverse)("name","title",5,0,10,map)  

""" 
if __name__ == "__main__":
    import traceback
    #path = "/exp/minerva/data/users/hsu/merged_files/merged-1558038217.root"
    #path = "/pnfs/minerva/persistent/users/jyhan/NuECCQE/v21r1p1_recoilE_final/mcme1A/grid/central_value/minerva/ana/v21r1p1/00/11/00/17/SIM_minerva_00110017_Subruns_0325_NuECCQE_Ana_Tuple_v21r1p1.root"
    path = "/pnfs/minerva/persistent/DataPreservation/p4/FullDetector/Merged_mc_ana_me1A_DualVertex_p4/MasterAnaDev_mc_AnaTuple_run00110011_Playlist.root"

    chainWrapper = PlotUtils.ChainWrapper("MasterAnaDev")
    chainWrapper.Add(path)
    chainWrapper.GetValue("prong_part_score",0)
    univs = GetAllSystematicsUniverses(chainWrapper,False)
    # 1. Get a test universe instance
    test_univ = univs[list(univs.keys())[0]][0]

    # 2. Define a temporary wrapper function that prints a stack trace
    def trace_flux_weight(*args, **kwargs):
        print("\n!!! GetFluxAndCVWeight was called here: !!!")
        traceback.print_stack() # This prints the exact chain of files/lines that led here
        return 1.0 # Return a dummy weight so it doesn't crash the rest of the calculation

    # 3. Inject it into your universe instance
    #test_univ.GetFluxAndCVWeight = trace_flux_weight

    # 4. Now trigger GetWeight for just this universe
    test_univ.SetEntry(6)
    #test_univ.GetWeight(bkgtuning=False)
    # In your test script where you have test_univ:

    # 1. Call with default (letting it decide)
    wgt_auto = test_univ.GetRPAWeight()() 

    # 2. Force it to be an electron neutrino (PDG = 12)
    wgt_nue = test_univ.GetRPAWeight()(-99., 12) 

    # 3. Force it to be a muon neutrino (PDG = 14)
    wgt_numu = test_univ.GetRPAWeight()(-99., 14) 

    print(f"Auto: {wgt_auto}, Forced nue: {wgt_nue}, Forced numu: {wgt_numu}")
    #for u in univs.keys():
    #    print(u)
    #    for univ in univs[u]:
    #        univ.SetEntry(4)
    #        weight = univ.GetWeight(False)
    #        print(univ,weight)
    #    print("")

if __name__ == "__main__":
    import ROOT
    from ROOT import PlotUtils
    import traceback

    ROOT.gSystem.Load("libPlotUtils.so")
    
    path = "/pnfs/minerva/persistent/DataPreservation/p4/FullDetector/Merged_mc_ana_me1A_DualVertex_p4/MasterAnaDev_mc_AnaTuple_run00110011_Playlist.root"

    chainWrapper = PlotUtils.ChainWrapper("MasterAnaDev")
    chainWrapper.Add(path)
    
    univs = GetAllSystematicsUniverses(chainWrapper, False)
    test_univ = univs[list(univs.keys())[0]][0]

    print("Scanning for a valid CCQE interaction on Carbon (mc_intType==1, mc_targetZ>=6)...")
    valid_entry = None
    for entry in range(chainWrapper.GetEntries()):
        test_univ.SetEntry(entry)
        if test_univ.GetInt("mc_intType") == 1 and test_univ.GetInt("mc_targetZ") >= 6:
            valid_entry = entry
            break

    if valid_entry is None:
        print("Couldn't find a matching QE event in this file sample.")
    else:
        print(f"Found valid event at Entry {valid_entry}. Testing RPA variations...\n")
        test_univ.SetEntry(valid_entry)
        
        # --- TEST 1: Force Muon Neutrino Mode (14) ---
        # Reset the C++ lock by calling a script fresh if you've already locked it,
        # but since SetAnalysisNuPDG blocks double setting, let's look at the result:
        ROOT.PlotUtils.MinervaUniverse.SetAnalysisNuPDG(12)
        wgt_numu = test_univ.GetRPAWeight()
        
        # --- TEST 2: See what happens for Electron Neutrino Mode (12) ---
        # NOTE: Because SetAnalysisNuPDG blocks setting a second time, 
        # we can call the underlying tool directly to bypass the C++ lockout for this test!
        q0 = test_univ.Getq0True() / 1000.0
        q3 = test_univ.Getq3True() / 1000.0
        useNX = test_univ.IsProcessingNX()
        targetZ = test_univ.GetTargetZTrue()
        rpaMat = test_univ.GetRPAMaterials()
        
        # Directly querying the low-level tool for flavor 12 (nu_e) and 14 (nu_mu)
        wgt_tool_numu = PlotUtils.weightRPA_cv_and_var(useNX, targetZ, 14, rpaMat).getWeight(q0, q3)
        wgt_tool_nue  = PlotUtils.weightRPA_cv_and_var(useNX, targetZ, 12, rpaMat).getWeight(q0, q3)

        print(f"Kinematics for Entry {valid_entry}: q0 = {q0:.3f} GeV, q3 = {q3:.3f} GeV")
        print(f"-> RPA Weight via universe wrapper (PDG 14): {wgt_numu}")
        print(f"-> Low-level Tool directly (Forced nu_mu 14): {wgt_tool_numu}")
        print(f"-> Low-level Tool directly (Forced nu_e  12): {wgt_tool_nue}")

if __name__ == "__main__":
    import ROOT
    from ROOT import PlotUtils
    import traceback

    ROOT.gSystem.Load("libPlotUtils.so")
    
    path = "/pnfs/minerva/persistent/DataPreservation/p4/FullDetector/Merged_mc_ana_me1A_DualVertex_p4/MasterAnaDev_mc_AnaTuple_run00110011_Playlist.root"

    chainWrapper = PlotUtils.ChainWrapper("MasterAnaDev")
    chainWrapper.Add(path)
    
    # 1. Initialize your system universes
    univs = GetAllSystematicsUniverses(chainWrapper, False)
    test_univ = univs[list(univs.keys())[0]][0]  # Grab the CV universe
    
    # --- IMPORTANT: Ensure the monkey-patch is REMOVED/COMMENTED OUT ---
    # test_univ.GetFluxAndCVWeight = trace_flux_weight 

    print("Scanning the file for real nu_e and nu_mu true events...")
    
    nue_entry = None
    numu_entry = None
    n_entries = chainWrapper.GetEntries()

    # 2. Skim entries to find our test cases using the "mc_incoming" branch
    for entry in range(n_entries):
        if nue_entry is not None and numu_entry is not None:
            break  # Stop searching once we have one of each
            
        test_univ.SetEntry(entry)
        pdg = test_univ.GetInt("mc_incoming")
        
        # PDG 12 = electron neutrino, PDG 14 = muon neutrino
        if abs(pdg) == 12 and nue_entry is None:
            nue_entry = entry
            print(f"Found a true nu_e event at Entry: {entry}")
            
        elif abs(pdg) == 14 and numu_entry is None:
            numu_entry = entry
            print(f"Found a true nu_mu event at Entry: {entry}")

    print("\n--- Running Real Weight Tests ---")

    # 3. Test the real nu_e event
    if nue_entry is not None:
        test_univ.SetEntry(nue_entry)
        true_pdg = test_univ.GetInt("mc_incoming")
        true_enu = test_univ.GetDouble("mc_incomingE") * 1e-3
        
        # Call it with empty parentheses to let it use the internal dynamic logic
        wgt_auto = test_univ.GetFluxAndCVWeight()
        print(f"[Real nu_e Case] Entry {nue_entry}: True PDG={true_pdg}, True Enu={true_enu:.3f} GeV")
        print(f"   -> Resulting Flux Weight: {wgt_auto}, wgt_nue = {test_univ.GetFluxAndCVWeight(-99., 12)}, wgt_numu = {test_univ.GetFluxAndCVWeight(-99., 14)  }\n")
    else:
        print("Could not find a nu_e event in this short scan range.")

    # 4. Test the real nu_mu event
    if numu_entry is not None:
        test_univ.SetEntry(numu_entry)
        true_pdg = test_univ.GetInt("mc_incoming")
        true_enu = test_univ.GetDouble("mc_incomingE") * 1e-3
        
        wgt_auto = test_univ.GetFluxAndCVWeight()
        print(f"[Real nu_mu Case] Entry {numu_entry}: True PDG={true_pdg}, True Enu={true_enu:.3f} GeV")
        print(f"   -> Resulting Flux Weight: {wgt_auto}\n")
    else:
        print("Could not find a nu_mu event in this short scan range.")

"""
