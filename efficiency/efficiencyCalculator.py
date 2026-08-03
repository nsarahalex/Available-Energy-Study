import ROOT
import PlotUtils
from config.AnalysisConfig import AnalysisConfig
from config.SystematicsConfig import CONSOLIDATED_ERROR_GROUPS,DETAILED_ERROR_GROUPS
from tools import Utilities,PlotTools

ROOT.TH1.AddDirectory(False)
ROOT.gStyle.SetPadBottomMargin(0.15)
ROOT.gStyle.SetPadLeftMargin(0.15)



def GetPOTScale(data_path,mc_path):
    pots = [None,None]
    for i,t in enumerate(["data","mc"]):
        path = [data_path,mc_path][i]
        try:
            pots[i]= getPOTFromFile(path) or getPOT(playlist,t,ntuple_tag)
        except KeyError:
            pots[i]=None
    pot_scale = pots[0]/pots[1] if pots.count(None) == 0 else 1.0
    print(pot_scale)
    return pot_scale

def getPOTFromFile(filename):
    metatree = ROOT.TChain("Meta")
    if metatree.Add(filename,-1):
        return ROOT.PlotUtils.POTCounter().getPOTfromTChain(metatree)
    else:
        return None



playlist = AnalysisConfig.playlist
Eel_mc_file = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_mc"+str(playlist)+"_collab1_fspline.root"
#Eel_mc_file = "/exp/minerva/app/users/nalex/nccoh/CC-NuE-XSec/tools/kin_dist_"+str(playlist)+"_final_weightedmc.root"
Eel_rootFile = ROOT.TFile.Open(Eel_mc_file,"READ")

Iue_mc_file = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_mc"+str(playlist)+"_collab1_fspline.root"
#Iue_mc_file = "/exp/minerva/app/users/nalex/nccoh/CC-NuE-XSec/tools/kin_dist_"+str(playlist)+"_iue_final_weightedmc.root"
Iue_rootFile = ROOT.TFile.Open(Iue_mc_file,"READ")

data_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_data"+str(playlist)+"_collab1_fspline.root"
pot_scale = GetPOTScale(data_path,Eel_mc_file)
iue_pot_scale = GetPOTScale(data_path,Iue_mc_file)
print("pot_scale=",pot_scale)
print("iue_pot_scale=",iue_pot_scale)
Eel = Eel_rootFile.Eel.Clone()
IUE = Iue_rootFile.InlineUpstream_Energy.Clone()
pion_numerator = Eel_rootFile.PiZeroE_NCD_NCDiff.Clone()      #PiZeroE_NCD.Clone() #_NCDiff.Clone()   # PiZeroE_NCCohPi0
pion_denominator = Eel_rootFile.true_Pi0E_NCD.Clone()

pion_numerator.AddMissingErrorBandsAndFillWithCV(Eel)
pion_denominator.AddMissingErrorBandsAndFillWithCV(Eel)
pion_numerator.Scale(pot_scale)
pion_denominator.Scale(pot_scale)

pion_efficiency = pion_numerator.Clone()
pion_efficiency.Divide(pion_numerator,pion_denominator,1.0,1.0)
pion_efficiency.GetYaxis().SetTitle("Efficiency")
pion_efficiency.SetTitle("Pion Energy Efficiency")
pion_efficiency.SetName("pion_efficiency")
pion_efficiency.GetCVHistoWithError()#.Print("all")
pion_efficiency.Print("All")
efficiencyFile = ROOT.TFile.Open("/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/"+str(playlist)+"_calculatedEfficiency.root","RECREATE")
pion_efficiency.GetXaxis().SetTitleFont(62)
pion_efficiency.GetXaxis().SetTitleSize(0.045)
pion_efficiency.GetYaxis().SetTitleFont(62)
pion_efficiency.GetYaxis().SetTitleSize(0.045)
pion_efficiency.SetTitleFont(62)
pion_efficiency.SetLabelFont(62,"xyz")
pion_efficiency.SetMarkerStyle(21)
pion_efficiency.SetMarkerSize(2)
pion_efficiency.SetLineWidth(4)
pion_efficiency.SetStats(0)
pion_efficiency.Write()

pion_canvas = ROOT.TCanvas("c2","c2",1600,1200)
pion_eff_err = pion_efficiency#.GetCVHistoWithError()
pion_eff_err.Draw("MINO")  #MIN0
pion_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pionE_efficiency_"+str(playlist)+".png","png")

Efficiency_numerator_denominator_canvas = ROOT.TCanvas("c1","c1",1600,1200)
numerator = pion_numerator.GetCVHistoWithError()
denominator = pion_denominator.GetCVHistoWithError()
numerator.GetXaxis().SetTitleFont(62)
numerator.GetXaxis().SetTitleSize(0.045)
numerator.GetYaxis().SetTitleFont(62)
numerator.GetYaxis().SetTitleSize(0.045)
numerator.SetTitle("Numerator, PiZeroE_NCDiff, signal conribution to pion energy")
numerator.SetTitleFont(62)
numerator.SetLabelFont(62,"xyz")
numerator.SetMarkerStyle(21)
numerator.SetLineWidth(4)
numerator.SetStats(0)
numerator.Scale(1,"width")
#numerator.Draw("MINO E1")
denominator.SetLineWidth(4)
denominator.SetTitle("Denominator,true_pizeroE, pion energies ignoring selections")
denominator.SetMarkerStyle(21)
denominator.SetLineColor(2)
denominator.SetStats(0)
denominator.Scale(1,"width")
denominator.Draw("MINO E1")
numerator.Draw("MINO E1 SAME")
ROOT.gPad.BuildLegend(0.5,0.5,0.8,0.8)
Efficiency_numerator_denominator_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/BWN_pionE_Efficiency_numerator_denominator_"+str(playlist)+"_.png","png")

Efficiency_numerator_denominator_canvas.SetLogy()
Efficiency_numerator_denominator_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/BWN_pionE_Efficiency_numerator_denominator_"+str(playlist)+"_log_.png","png")

error_canvas = ROOT.TCanvas("c1","c1",1600,1200)
PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
PlotTools.MakeErrPlot(Eel_rootFile.PiZeroE_NCD_NCDiff.Clone())
error_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pionE_numerator_error.png","png")
PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
PlotTools.MakeErrPlot(Eel_rootFile.true_Pi0E_NCD.Clone())
error_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pionE_denominator_error.png","png")
 


Efficiency_error_canvas = ROOT.TCanvas("c1","c1",1600,1200)
PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
PlotTools.MakeErrPlot(pion_efficiency)
PlotTools.MNVPLOTTER.axis_maximum = 0.2
Efficiency_error_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Efficiency_Error_"+str(playlist)+".png","png")




t_numerator = Eel_rootFile.tDef_NCdiff_NCDiff.Clone()   
t_denominator = Eel_rootFile.true_t_NCD.Clone()

t_numerator.AddMissingErrorBandsAndFillWithCV(Eel)
t_denominator.AddMissingErrorBandsAndFillWithCV(Eel)
t_numerator.Scale(pot_scale)
t_denominator.Scale(pot_scale)

t_efficiency = t_numerator.Clone()
t_efficiency.Divide(t_numerator,t_denominator,1.0,1.0)
t_efficiency.GetYaxis().SetTitle("Efficiency")
t_efficiency.SetTitle("t Efficiency")
t_efficiency.SetName("t_efficiency")
t_efficiency.GetCVHistoWithError()#.Print("all")
t_efficiency.Print("All")
t_efficiency.GetXaxis().SetTitleFont(62)
t_efficiency.GetXaxis().SetTitleSize(0.045)
t_efficiency.GetYaxis().SetTitleFont(62)
t_efficiency.GetYaxis().SetTitleSize(0.045)
t_efficiency.SetTitleFont(62)
t_efficiency.SetLabelFont(62,"xyz")
t_efficiency.SetMarkerStyle(21)
t_efficiency.SetMarkerSize(2)
t_efficiency.SetLineWidth(4)
t_efficiency.SetStats(0)
t_efficiency.Write()

t_canvas = ROOT.TCanvas("c2","c2",1600,1200)
t_eff_err = t_efficiency#.GetCVHistoWithError()
t_eff_err.Draw("MINO")  #MIN0
#t_canvas.SetLogx()
t_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_efficiency_"+str(playlist)+".png","png")

t_Efficiency_numerator_denominator_canvas = ROOT.TCanvas("c1","c1",1600,1200)
tnumerator = t_numerator.GetCVHistoWithError()
tdenominator = t_denominator.GetCVHistoWithError()
tnumerator.GetXaxis().SetTitleFont(62)
tnumerator.GetXaxis().SetTitleSize(0.045)
tnumerator.GetYaxis().SetTitleFont(62)
tnumerator.GetYaxis().SetTitleSize(0.045)
tnumerator.SetTitle("Numerator, t_NCDiff, signal conribution to t")
tnumerator.SetTitleFont(62)
tnumerator.SetLabelFont(62,"xyz")
tnumerator.SetMarkerStyle(21)
tnumerator.SetLineWidth(4)
tnumerator.SetStats(0)
tnumerator.Scale(1,"width")
#tnumerator.Draw("MINO E1")
tdenominator.SetLineWidth(4)
tdenominator.SetTitle("Denominator,true_t, t ignoring selections")
tdenominator.SetMarkerStyle(21)
tdenominator.SetLineColor(2)
tdenominator.SetStats(0)
tdenominator.Scale(1,"width")
tdenominator.Draw("MINO E1")
tnumerator.Draw("MINO E1 SAME")
ROOT.gPad.BuildLegend(0.5,0.5,0.8,0.8)
t_Efficiency_numerator_denominator_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/BWN_t_Efficiency_numerator_denominator_"+str(playlist)+"_.png","png")

t_Efficiency_numerator_denominator_canvas.SetLogy()
t_Efficiency_numerator_denominator_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/BWN_t_Efficiency_numerator_denominator_"+str(playlist)+"_log_.png","png")

t_error_canvas = ROOT.TCanvas("c1","c1",1600,1200)
PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
PlotTools.MakeErrPlot(Eel_rootFile.tDef_NCdiff_NCDiff.Clone())
t_error_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_numerator_error.png","png")
#PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
#PlotTools.MakeErrPlot(Iue_rootFile.true_t_NCD.Clone())
#error_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_denominator_error.png","png")

t_Efficiency_error_canvas = ROOT.TCanvas("c1","c1",1600,1200)
PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
PlotTools.MakeErrPlot(t_efficiency)
PlotTools.MNVPLOTTER.axis_maximum = 0.2
t_Efficiency_error_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_Efficiency_Error_"+str(playlist)+".png","png")


efficiencyFile.Close()
Eel_rootFile.Close()
Iue_rootFile.Close()
