import ROOT
import PlotUtils
from tools.PlotLibrary import HistHolder
from config.AnalysisConfig import AnalysisConfig
from config.DrawingConfig import Categories
import numpy as np
COLORS=ROOT.MnvColors.GetColors()
COLORS.push_back(ROOT.kGray)    
COLORS.push_back(ROOT.kMagenta)
print(COLORS)
weighting_playlist=AnalysisConfig.playlist
def getPOTFromFile(filename):
    metatree = ROOT.TChain("Meta")
    if metatree.Add(filename,-1):
        return ROOT.PlotUtils.POTCounter().getPOTfromTChain(metatree)
    else:
        return None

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
mc_path = "/exp/minerva/app/users/nalex/nccoh/Eavail/results/kin_dist_mc"+str(weighting_playlist)+"_collab1_MAD.root"
mc_file = ROOT.TFile.Open(mc_path)
data_path = "/exp/minerva/app/users/nalex/nccoh/Eavail/results/kin_dist_data"+str(weighting_playlist)+"_collab1_MAD.root"
data_file = ROOT.TFile.Open(data_path)

pot_scale = GetPOTScale(data_path,mc_path)

data_hists_needed = HistHolder("trueEavail_vs_recoEavail_truth_tag",data_file,"Diffractive",False,pot=1.0)
mc_hists_needed = HistHolder("trueEavail_vs_recoEavail_truth_tag",mc_file,"Diffractive",True, pot = pot_scale)
print("data_hists_needed=",data_hists_needed)
data_hists_needed.POTScale(False)
mc_hists_needed.POTScale(False)
data_hist = data_hists_needed.GetHist()
mc_hist = mc_hists_needed.GetHist()

hist, color, title = mc_hists_needed.GetCateList(Categories)
canvas = ROOT.TCanvas("canvas", "Canvas Title", 800, 600)
print(hist,color,title)
# Set up the first histogram on the canvas
hist[0].SetMarkerColor(COLORS[7])
hist[0].SetLineColor(COLORS[7]) 
hist[0].SetMarkerSize(0.5)
hist[0].SetMarkerStyle(20) 
hist[0].SetLineWidth(3)
hist[0].SetTitle(title[0])  
#hist[0].Draw("P")  
print(len(hist))
# Loop through the remaining histograms and add them to the canvas
#for i in range(1, len(hist)):
for i in range(len(hist)):    
    #k = [7,8,9,6,1,0,3,5,4,2]
    #k = [7,1,0,3,5,4,2]
    hist[i].SetMarkerColor(COLORS[i])
    hist[i].SetLineColor(COLORS[i])
    #hist[i].SetMarkerColor(COLORS[k[i]]) 
    #hist[i].SetLineColor(COLORS[k[i]])
    hist[i].SetLineWidth(3)
    hist[i].SetMarkerStyle(20)  
    hist[i].SetMarkerSize(0.5)
    hist[i].SetTitle(title[i])  
    hist[i].Draw("P SAME")  

# Add a legend
legend = ROOT.TLegend(0.1, 0.75, 0.35, 0.95)  # Position the legend (x1, y1, x2, y2)
for i in range(len(hist)):
    legend.AddEntry(hist[i], title[i], "l") 
legend.Draw()

canvas.SetTitle("Scatter plot")
hist[0].GetXaxis().SetRangeUser(0,1.2)
hist[0].GetYaxis().SetRangeUser(0,1.2)
#canvas.GetXaxis().SetTitle("X-Axis Label")
#canvas.GetYaxis().SetTitle("Y-Axis Label")


canvas.Update()
canvas.SaveAs("/exp/minerva/app/users/nalex/nccoh/Eavail/"+str(weighting_playlist)+"_scatter_plot_1.png")
canvas.Draw()



