# Nimmy Sarah
# Matrix Unfolding using SVD for Coherent Pion Production

import ROOT
import numpy as np
import math
import PlotUtils
from collections import OrderedDict
from array import array

from config.AnalysisConfig import AnalysisConfig
from tools import Utilities,PlotTools
from config.SystematicsConfig import CONSOLIDATED_ERROR_GROUPS,DETAILED_ERROR_GROUPS

ROOT.TH1.AddDirectory(False)
ROOT.gROOT.SetBatch(True)
ROOT.gStyle.SetOptStat(0)

# Classes to convert ROOT histograms into numpy arrays with values, error, and binning
class Variable1D:
    def __init__(self,name,filePath,skipFirst = False,isEfficiency = False,univ_type = None,univ_num = None):
        self.name = name
        self.isCV = not bool(univ_type)
        self.isEfficiency = isEfficiency
        if self.isCV:
            self.values,self.error,self.bins = self.GetCVValsErrorandBins(name,filePath,skipFirst)
            self.universes = self.UniverseListAssembler(name,filePath,skipFirst)
        else: 
            self.univ_type = univ_type
            self.univ_num = univ_num
            self.values,self.error,self.bins = self.GetUnivValsErrorandBins(name,filePath,skipFirst,univ_type,univ_num)
        #if self.isEfficiency: self.values = np.ones(len(self.values)) # For testing with no efficiency

    def GetCVValsErrorandBins(self,name,filePath,skipFirst):
        dataFile = ROOT.TFile.Open(filePath,"READ")
        dataHist = eval("dataFile."+str(name)+".Clone()")
        self.hist = dataHist.Clone()
        dataArray = np.zeros(dataHist.GetNbinsX()-skipFirst)
        errorArray = np.zeros(dataHist.GetNbinsX()-skipFirst)
        dataBins = np.zeros(len(dataArray)+1)
        for i in range(len(dataArray)):
            dataArray[i] = dataHist.GetBinContent(i+1+skipFirst)
            errorArray[i] = dataHist.GetBinError(i+1+skipFirst)
            dataBins[i] = dataHist.GetBinLowEdge(i+1+skipFirst)
        dataBins[i+1] = dataHist.GetBinLowEdge(i+2+skipFirst) # Gets upper edge of last bin
        return dataArray,errorArray,dataBins

    def UniverseListAssembler(self,name,filePath,skip1st):
        dataFile = ROOT.TFile.Open(filePath,"READ")
        dataHist = eval("dataFile."+str(name)+".Clone()")
        universedict = {}
        for error_type in dataHist.GetErrorBandNames():
            print("1D errrortype=",error_type)
            error_type_univ_list = []
            for k in range(dataHist.GetVertErrorBand(error_type).GetNHists()):
                error_type_univ_list.append(Variable1D(name,filePath,skipFirst = skip1st, isEfficiency = self.isEfficiency,univ_type = error_type,univ_num = k))
            universedict[str(error_type)] = error_type_univ_list
        return universedict

    def GetUnivValsErrorandBins(self,name,filePath,skipFirst,error_type,k):
        dataFile = ROOT.TFile.Open(filePath,"READ")
        dataHist = eval("dataFile."+str(name)+".Clone()")
        self.hist = dataHist.Clone()
        dataArray = np.zeros(dataHist.GetVertErrorBand(error_type).GetHist(k).GetNbinsX()-skipFirst)
        errorArray = np.zeros(dataHist.GetVertErrorBand(error_type).GetHist(k).GetNbinsX()-skipFirst)
        dataBins = np.zeros(len(dataArray)+1)
        for i in range(len(dataArray)):
            dataArray[i] = dataHist.GetVertErrorBand(error_type).GetHist(k).GetBinContent(i+1+skipFirst)
            errorArray[i] = dataHist.GetVertErrorBand(error_type).GetHist(k).GetBinError(i+1+skipFirst)
            dataBins[i] = dataHist.GetVertErrorBand(error_type).GetHist(k).GetBinLowEdge(i+1+skipFirst)
        dataBins[i+1] = dataHist.GetVertErrorBand(error_type).GetHist(k).GetBinLowEdge(i+2+skipFirst) # Gets upper edge of last bin
        return dataArray,errorArray,dataBins

class MigrationMatrix:
    def __init__(self,name,filePath,skipFirstX = False, univ_type = None,univ_num = None,tag = False):
        self.name = name
        self.isCV = not bool(univ_type)
        if self.isCV:
            self.values,self.error,self.xbins,self.ybins = self.GetCVValsErrorandBins(name,filePath,skipFirstX,tag)
            self.universes = self.UniverseListAssembler(name,filePath,skipFirstX,tag)
        else:
            self.univ_type = univ_type
            self.univ_num = univ_num
            self.values,self.error,self.xbins,self.ybins = self.GetUnivValsErrorandBins(name,filePath,skipFirstX,univ_type,univ_num,tag)

    def GetCVValsErrorandBins(self,name,filePath,skipFirstX,tag):
        dataFile = ROOT.TFile.Open(filePath,"READ")
        if tag:
            dataHist = eval("dataFile."+str(name)+"_NCDiff.Clone()")
            #dataHist.AddMissingErrorBandsAndFillWithCV(Eel.hist)
        else: 
            dataHist = eval("dataFile."+str(name)+"_NCDiff.Clone()") #_NCDiff
            #dataHist.AddMissingErrorBandsAndFillWithCV(IUE.hist)
        self.hist = dataHist.Clone()
        dataArray = np.zeros((dataHist.GetNbinsY(),dataHist.GetNbinsX()-skipFirstX))
        errorArray = np.zeros((dataHist.GetNbinsY(),dataHist.GetNbinsX()-skipFirstX))
        for i in range(len(dataArray)):
            for j in range(len(dataArray[0])):
                dataArray[i,j] = dataHist.GetBinContent(j+1+skipFirstX,i+1)
                errorArray[i,j] = dataHist.GetBinError(j+1+skipFirstX,i+1)
        print("dataArray=",dataArray)
        for i in range(len(dataArray)):
            errorArray[i] /= np.sum(errorArray[i])  #nimmy changed this from /=np.sum(dataArray[i])
            dataArray[i] /= np.sum(dataArray[i])
        dataArray = np.transpose(dataArray)
        errorArray = np.transpose(errorArray)
        ybins = np.zeros(len(dataArray)+1)
        xbins = np.zeros(len(dataArray[0])+1)
        yaxis = dataHist.GetYaxis()
        xaxis = dataHist.GetXaxis()
        for i in range(len(ybins)):
            ybins[i] = yaxis.GetBinLowEdge(i+1)
        for j in range(len(xbins)):
            xbins[j] = xaxis.GetBinLowEdge(j+1+skipFirstX)
        #for i in range(len(xbins)-1): # this chunk is for xbin normalized migration
        #    dataArray[:,i] /= (xbins[i+1]-xbins[i])
        #for i in range(len(dataArray)): dataArray[i] /= np.sum(dataArray[i])
        return dataArray,errorArray,xbins,ybins

    def UniverseListAssembler(self,name,filePath,skip1stX,tag):
        dataFile = ROOT.TFile.Open(filePath,"READ")
        if tag:
            dataHist = eval("dataFile."+str(name)+"_NCDiff.Clone()")
            dataHist.AddMissingErrorBandsAndFillWithCV(Eel.hist)
        else:
            dataHist = eval("dataFile."+str(name)+"_NCDiff.Clone()")
            dataHist.AddMissingErrorBandsAndFillWithCV(IUE.hist)
        #dataHist.AddMissingErrorBandsAndFillWithCV(Eel.hist)
        universedict = {}
        for error_type in dataHist.GetErrorBandNames():
            print("migration_error = ",error_type)
            error_type_univ_list = []
            for k in range(dataHist.GetVertErrorBand(error_type).GetNHists()):
                error_type_univ_list.append(MigrationMatrix(name,filePath,skipFirstX = skip1stX,univ_type = error_type,univ_num = k,tag=tag))
            universedict[str(error_type)] = error_type_univ_list
        return universedict

    def GetUnivValsErrorandBins(self,name,filePath,skipFirstX,error_type,k,tag):
        dataFile = ROOT.TFile.Open(filePath,"READ")
        if tag:
            dataHist = eval("dataFile."+str(name)+"_NCDiff.Clone()")
            dataHist.AddMissingErrorBandsAndFillWithCV(Eel.hist)
        else:
            dataHist = eval("dataFile."+str(name)+"_NCDiff.Clone()")
            dataHist.AddMissingErrorBandsAndFillWithCV(IUE.hist)
        dataArray = np.zeros((dataHist.GetNbinsY(),dataHist.GetNbinsX()-skipFirstX))
        errorArray = np.zeros((dataHist.GetNbinsY(),dataHist.GetNbinsX()-skipFirstX))
        for i in range(len(dataArray)):
            for j in range(len(dataArray[0])):
                dataArray[i,j] = dataHist.GetVertErrorBand(error_type).GetHist(k).GetBinContent(j+1+skipFirstX,i+1)
                errorArray[i,j] = dataHist.GetVertErrorBand(error_type).GetHist(k).GetBinError(j+1+skipFirstX,i+1)
        for i in range(len(dataArray)):
            errorArray[i] /= np.sum(errorArray[i])    #nimmy changed this from /=np.sum(dataArray[i])
            dataArray[i] /= np.sum(dataArray[i])
        dataArray = np.transpose(dataArray)
        errorArray = np.transpose(errorArray)
        ybins = np.zeros(len(dataArray)+1)
        xbins = np.zeros(len(dataArray[0])+1)
        yaxis = dataHist.GetYaxis()
        xaxis = dataHist.GetXaxis()
        for i in range(len(ybins)):
            ybins[i] = yaxis.GetBinLowEdge(i+1)
        for j in range(len(xbins)):
            xbins[j] = xaxis.GetBinLowEdge(j+1+skipFirstX)
        #for i in range(len(xbins)-1): # this chunk is for xbin normalized migration
        #    dataArray[:,i] /= (xbins[i+1]-xbins[i])
        #for i in range(len(dataArray)): dataArray[i] /= np.sum(dataArray[i])

        return dataArray,errorArray,xbins,ybins


def pres_format(value,uncertainty): # Only works for floats
    place = int(math.floor(math.log10(uncertainty))) - 1
    final_value = round(value,-place)
    final_uncertainty = round(uncertainty,-place)
    if final_value == int(final_value) and final_uncertainty == int(final_uncertainty): 
        final_value = int(final_value)
        final_uncertainty = int(final_uncertainty)
        return str(final_value) +" ± "+ str(final_uncertainty)
    if str(final_uncertainty)[-2] == "0":
        extrauncert0 = "0"
    else: extrauncert0 = ""
    if len((str(final_value).split("."))[1]) != len((str(final_uncertainty).split("."))[1])+len(extrauncert0):
        zerostoadd = str("0"*(len((str(final_uncertainty).split("."))[1])-(len((str(final_value).split("."))[1])+len(extrauncert0))))
        return str(final_value) + zerostoadd + " ± "+ str(final_uncertainty) + extrauncert0
    return str(final_value) +" ± "+ str(final_uncertainty)

class Fitter(ROOT.Math.Functor):
    def Populate(self,data,migration,efficiency):
        self.data = data
        self.migration = migration
        self.efficiency = efficiency
        self.populated = True

    def DoEval(self,r_vec):
        return self.CalcChi2(r_vec[0],r_vec[1])

    def CalcChi2(self,N,b):
        fit = self.x_bin_maker(N,b)
        total_variance = 0
        for i in range(len(fit)):
            total_variance += (self.data.values[i]-fit[i])**2/((self.data.error[i])**2)
        return total_variance

    def x_bin_maker(self,N,b): # r_vec is [N,b]
        y_bin_vals = self.y_bin_maker(N,b)
        x_bin_vals = np.dot(self.migration.values,y_bin_vals)
        return x_bin_vals

    def y_bin_maker(self,N,b,reco = True): # r_vec is [N,b]
        true_y_bin_vals = np.zeros(len(self.data.values))
        for i in range(len(self.migration.values)):
            true_y_bin_vals[i] = IntegralofdN_dt(N,b,self.migration.ybins[i],self.migration.ybins[i+1])   #ybins
        if reco:
            reco_y_bin_vals = true_y_bin_vals * self.efficiency.values
            return reco_y_bin_vals
        else: return true_y_bin_vals
    
    def GetFittedBinErrorX(self,N,b,dN,db,rho): # Finds error in truth space based on exponential distribution
        jacobian = np.zeros((len(self.migration.values),2))
        for i in range(len(self.migration.values)):
            ti = self.migration.ybins[i] # ti and tf are the bin edges
            tf = self.migration.ybins[i+1]
            dF_dN = (np.exp(-ti/b)-np.exp(-tf/b))*self.efficiency.values[i]
            dF_db = (N*(ti*np.exp(-ti/b)-tf*np.exp(-tf/b))/(b**2))*self.efficiency.values[i]
            jacobian[i] = [dF_dN,dF_db]
        cov_matrix_param = np.array([[dN**2,rho*dN*db],[rho*dN*db,db**2]])
        cov_matrix_y = jacobian @ cov_matrix_param @ np.transpose(jacobian)
        #CovtoCorrMatrix(cov_matrix_y,None,isCV=self.data.isCV)
        cov_matrix_x = self.migration.values @ cov_matrix_y @ np.transpose(self.migration.values)
        return np.sqrt(np.diagonal(cov_matrix_x))

    def GetFittedBinErrorY(self,N,b,dN,db,rho): # Finds error in truth space based on exponential distribution 
        binerrors = np.zeros(len(self.migration.values))
        for i in range(len(self.migration.values)):
            ti = self.migration.ybins[i] # ti and tf are the bin edges
            tf = self.migration.ybins[i+1]
            dF_db = N*(ti*np.exp(-ti/b)-tf*np.exp(-tf/b))/(b**2)*self.efficiency.values[i]
            dF_dN = (np.exp(-ti/b)-np.exp(-tf/b))*self.efficiency.values[i]
            binerrors[i] = np.sqrt((dF_dN*dN)**2+(dF_db*db)**2+2*rho*(dF_dN*dN)*(dF_db*db))
        return binerrors

    def NDim(self): return 2

    def Reset(self):
        self.data = None
        self.migration = None 
        self.efficiency = None
        self.populated = False

def CovtoCorrMatrix(cov_matrix,yname,printMatrix = True,isCV=True):
    if not isCV: return None
    corr_matrix = np.zeros(cov_matrix.shape)
    for i in range(len(cov_matrix)):
        for j in range(len(corr_matrix[0])):
            corr_matrix[i,j] = cov_matrix[i,j]/np.sqrt(cov_matrix[i,i]*cov_matrix[j,j])
    #if printMatrix: print(corr_matrix,"\n",yname)
    return corr_matrix

def MPInverse(matrix,Name):
    threshold = 0.5
    print(np.shape(matrix))
    svd = np.linalg.svd(matrix)
    Ustar = np.transpose(svd[0])
    V = np.transpose(svd[2])
    sigma = svd[1]
    print("Sigma=",sigma)
    if Name == "Eel":
    #    print("Eel")
        discarded = np.array([False,False,False,False,False,False,False,True ,True,True],dtype = bool)
    if Name == "IUE":
    #    print("IUE")
        discarded = np.array([False,False,False,True,True,True],dtype = bool)
    sigmaPlus = np.zeros((len(sigma),len(sigma)))
    for i in range(len(sigma)):
        #if discarded[i]:
        if sigma[i]< threshold:
            sigma[i] = 0
            sigmaPlus[i,i] = 0
        else: sigmaPlus[i,i] = 1/sigma[i]
    print(np.shape(V),np.shape(sigmaPlus),np.shape(Ustar))
    mpinverse = V @ sigmaPlus @ Ustar
    return mpinverse,threshold

def InverseMigration(data,migration,name):
    invmatrix,threshold = MPInverse(migration.values,name)
    reco_y_dist = np.dot(invmatrix,data.values)  # y=inv.x y=true, x=reco
    #true_y_dist = reco_y_dist / efficiency.values
    reco_y_error = np.zeros(len(migration.values[0]))
    
    for j in range(len(migration.values[0])):
       error_sum = 0
       for i in range(len(migration.values)):
           error_sum += (migration.values[j,i]**2)*abs(data.values[i])
       reco_y_error[j] = np.sqrt(error_sum)
    #true_y_error = reco_y_error / efficiency.values
    return reco_y_dist, reco_y_error
 
def MatrixTruthRecovery(data,migration,xname,yname,PiZeroE_NCDiff_dist): # These have to be the CV classes that include the universes
    print("migration shape = ",np.shape(migration.values))
    invmatrix,threshold = MPInverse(migration.values,xname)
    print("invmatrix shape=",np.shape(invmatrix),"data_shape=", np.shape(data.values))
    reco_y_dist = invmatrix @ data.values #truth
    x_predicted_dist = migration.values @ reco_y_dist #refolding truth to get reco
    nbins = PiZeroE_NCDiff_dist.GetNbinsX() 
    refold_pizeroE_dist = migration.values @ np.array([PiZeroE_NCDiff_dist.GetBinContent(bin_idx)for bin_idx in range(1, nbins + 1)])
    cov_root_x = data.hist.GetStatErrorMatrix()
    cov_matrix_x = np.zeros((cov_root_x.GetNrows(),cov_root_x.GetNcols()))
    for i in range(cov_root_x.GetNrows()):
        for j in range(cov_root_x.GetNcols()):
            cov_matrix_x[i,j] = cov_root_x[i,j]
    if np.sum(cov_matrix_x[1]) == 0: # This is in case the first column is empty which is the case for t
        cov_matrix_x = cov_matrix_x[2:len(cov_matrix_x)-1,2:len(cov_matrix_x[0])-1]
    else: cov_matrix_x = cov_matrix_x[1:len(cov_matrix_x)-1,1:len(cov_matrix_x[0])-1] 
    cov_matrix_y = invmatrix @ cov_matrix_x @ np.transpose(invmatrix) #cov_matrix_y = variance_in_true_coh
    Corr_matrix = CovtoCorrMatrix(cov_matrix_y,yname)
    new_cov_matrix_x = migration.values @ cov_matrix_y @ np.transpose(migration.values) #correlation matrix
    reco_y_error = np.sqrt(np.diagonal(cov_matrix_y)) #reco_y_error = cov0
    x_predicted_error = np.sqrt(np.diagonal(new_cov_matrix_x))
    reco_y_error_hist =  PlotUtils.MnvH1D(str(yname)+"_reco_y_error_hist","True "+str(yname)+" From Inverse Migration Matrix",len(migration.values),array("d",migration.ybins))
    correlation_hist = PlotUtils.MnvH2D(str(yname)+"_correlation_hist","True "+str(yname)+" From Inverse Migration Matrix",len(migration.values),array("d",migration.xbins),len(migration.values),array("d",migration.ybins)) 
    y_recovered_hist = PlotUtils.MnvH1D(str(yname)+"_recovered","True "+str(yname)+" From Inverse Migration Matrix",len(migration.values),array("d",migration.ybins))
    x_predicted_hist = PlotUtils.MnvH1D(str(xname)+"_matrixpredicted","Predicted "+str(xname)+" From MPInverse Matrix",len(migration.values[0]),array("d",migration.xbins))
    refold_pizeroE_hist = PlotUtils.MnvH1D(str(xname)+"_piZeroE_NCCoherent_refolded_Eel","piZeroE_refolded_Eel "+str(xname)+" From MPInverse Matrix",len(migration.values[0]),array("d",migration.xbins))
    for i in range(len(reco_y_dist)):
        y_recovered_hist.SetBinContent(i+1,reco_y_dist[i])
        y_recovered_hist.SetBinError(i+1,reco_y_error[i])
        reco_y_error_hist.SetBinContent(i+1,reco_y_error[i])
    for j in range(len(x_predicted_dist)):
        x_predicted_hist.SetBinContent(j+1,x_predicted_dist[j])
        x_predicted_hist.SetBinError(j+1,x_predicted_error[j])
        refold_pizeroE_hist.SetBinContent(j+1,refold_pizeroE_dist[j])
    x_predicted_hist.AddMissingErrorBandsAndFillWithCV(data.hist)
    refold_pizeroE_hist.AddMissingErrorBandsAndFillWithCV(data.hist)
    y_recovered_hist.AddMissingErrorBandsAndFillWithCV(data.hist)
    chi2 = CalChi2(x_predicted_dist,data.error,data.values)

    for ix in range(np.shape(Corr_matrix)[0]):
        for iy in range(np.shape(Corr_matrix)[1]):
            correlation_hist.SetBinContent(ix+1,iy+1,Corr_matrix[ix][iy])
#    for error_type in data.hist.GetErrorBandNames():
#        print("error_type=",error_type)
#        error_type = str(error_type) # I really hate that this line has to be here
#        
#        for k in range(data.hist.GetVertErrorBand(error_type).GetNHists()):
#            y_recovered_dist, y_recovered_error = InverseMigration(data.universes[error_type][k],migration.universes[error_type][k],xname)
#            x_predicted_dist = migration.universes[error_type][k].values @ y_recovered_dist
#            x_predicted_error = np.sqrt(np.diagonal(migration.universes[error_type][k].values @ np.power(np.diagflat(y_recovered_error),2) @ np.transpose(migration.universes[error_type][k].values)))
#            for i in range(len(y_recovered_dist)):
#                y_recovered_hist.GetVertErrorBand(error_type).GetHist(k).SetBinContent(i+1,y_recovered_dist[i])
#                y_recovered_hist.GetVertErrorBand(error_type).GetHist(k).SetBinError(i+1,y_recovered_error[i])
#            for j in range(len(x_predicted_dist)):
#                x_predicted_hist.GetVertErrorBand(error_type).GetHist(k).SetBinContent(j+1,x_predicted_dist[j])
#                x_predicted_hist.GetVertErrorBand(error_type).GetHist(k).SetBinError(j+1,x_predicted_error[j])
#                refold_pizeroE_hist.GetVertErrorBand(error_type).GetHist(k).SetBinContent(j+1,refold_pizeroE_dist[j])
    print("The Chi2 for the prediction found from the matrix in",xname,"is",str(chi2))
    return y_recovered_hist,x_predicted_hist,reco_y_error_hist,correlation_hist,chi2,threshold,refold_pizeroE_hist

def CalChi2(prediction,error,data): # These should all be numpy arrays
    chi2 = 0
    for i in range(len(prediction)):
        chi2 += (prediction[i]-data[i])**2/(error[i]**2)
    return chi2

def HistCalChi2(prediction,data):
    data = data.GetCVHistoWithError()
    chi2 = 0
    for i in range(data.GetNbinsX()):
        chi2 += (prediction.GetBinContent(i+1)-data.GetBinContent(i+1))**2/(data.GetBinError(i+1)**2)
    return chi2


def RunMinimizer(fitter):
    minimizer = ROOT.Math.Factory.CreateMinimizer("Minuit2")
    minimizer.SetTolerance(0.0001)
    Nstart = 1000
    bstart = 1
    startingStep = 0.01
    minimizer.SetFunction(fitter)
    minimizer.SetVariable(0,"N",Nstart,startingStep)
    minimizer.SetVariable(1,"b",bstart,startingStep)
    minimizer.SetVariableLowerLimit(0,0.0)
    minimizer.SetVariableLowerLimit(1,0.0)
    minimizer.Minimize()
    correlation = minimizer.Correlation(0,1)
    fit_result = [minimizer.X()[0],minimizer.X()[1]]
    fit_error = [minimizer.Errors()[0],minimizer.Errors()[1]]
    return fit_result,fit_error,correlation
def dN_dt(N,b,t):
    return N/b*np.exp(-t/b)

def IntegralofdN_dt(N,b,ti,tf):
    return N*(np.exp(-ti/b)-np.exp(-tf/b))

def ExponentialTruthFit(data,migration,efficiency,xname,yname): # These have to be the main data classes
    fitter = Fitter()
    fitter.Populate(data,migration,efficiency) # Until reset, the fitter holds the relevant distributions and migration matrix
    result,error,rho = RunMinimizer(fitter)
    print("Result =",result)
    y_fitted_dist = fitter.y_bin_maker(result[0],result[1],reco = True)  #was true
    y_fitted_error = fitter.GetFittedBinErrorY(result[0],result[1],error[0],error[1],rho)
    x_predicted_dist = fitter.x_bin_maker(result[0],result[1])
    x_predicted_error = fitter.GetFittedBinErrorX(result[0],result[1],error[0],error[1],rho)

    y_fitted_hist = PlotUtils.MnvH1D(str(yname)+"_fitted","True "+str(yname)+" Fitted from Exponential",len(migration.values),array("d",migration.ybins))
    x_predicted_hist = PlotUtils.MnvH1D(str(xname)+"_fit_prediction",str(xname)+" Predicted from "+str(yname)+" Fit",len(migration.values[0]),array("d",migration.xbins))
    b_hist = PlotUtils.MnvH1D("b_hist","Exponential Decay Parameter",1,array("d",[0,1]))
    for i in range(len(y_fitted_dist)):
        y_fitted_hist.SetBinContent(i+1,y_fitted_dist[i])
        y_fitted_hist.SetBinError(i+1,y_fitted_error[i])
    for j in range(len(x_predicted_dist)):
        x_predicted_hist.SetBinContent(j+1,x_predicted_dist[j])
        x_predicted_hist.SetBinError(j+1,x_predicted_error[j])
    b_hist.SetBinContent(1,result[1])
    b_hist.SetBinError(1,error[1])
    efficiency.hist.AddMissingErrorBandsAndFillWithCV(data.hist)
    y_fitted_hist.AddMissingErrorBandsAndFillWithCV(data.hist)
    #y_fitted_hist.AddMissingErrorBandsAndFillWithCV(efficiency.hist)
    x_predicted_hist.AddMissingErrorBandsAndFillWithCV(data.hist)
    b_hist.AddMissingErrorBandsAndFillWithCV(data.hist)
    print("N = "+pres_format(result[0],error[0])+", b = "+pres_format(result[1],error[1])+" cv"+yname)
    chi2 = fitter.CalcChi2(result[0],result[1])
    print("The Chi2 for the prediction found from the exponential fit in",xname,"is",str(chi2))
    fitter.Reset()

#    for error_type in data.hist.GetErrorBandNames():
#        error_type = str(error_type)
#        print("error_type=",error_type)
#        for k in range(data.hist.GetVertErrorBand(error_type).GetNHists()):
#            fitter.Populate(data.universes[error_type][k],migration.universes[error_type][k],efficiency.universes[error_type][k])
#            result,error,rho = RunMinimizer(fitter)
#            y_fitted_dist = fitter.y_bin_maker(result[0],result[1],reco = True)
#            y_fitted_error = fitter.GetFittedBinErrorY(result[0],result[1],error[0],error[1],rho)
#            x_predicted_dist = fitter.x_bin_maker(result[0],result[1])
#            x_predicted_error = fitter.GetFittedBinErrorX(result[0],result[1],error[0],error[1],rho)
#
#            for i in range(len(y_fitted_dist)):
#                y_fitted_hist.GetVertErrorBand(error_type).GetHist(k).SetBinContent(i+1,y_fitted_dist[i])
#                y_fitted_hist.GetVertErrorBand(error_type).GetHist(k).SetBinError(i+1,y_fitted_error[i])
#            for j in range(len(x_predicted_dist)):
#                x_predicted_hist.GetVertErrorBand(error_type).GetHist(k).SetBinContent(j+1,x_predicted_dist[j])
#                x_predicted_hist.GetVertErrorBand(error_type).GetHist(k).SetBinError(j+1,x_predicted_error[j])
#            b_hist.GetVertErrorBand(error_type).GetHist(k).SetBinContent(1,result[1])
#            b_hist.GetVertErrorBand(error_type).GetHist(k).SetBinError(1,error[1])
#            #print("N = "+pres_format(result[0],error[0])+", b = "+pres_format(result[1],error[1]),error_type,k)
#            b_hist_err = b_hist.GetCVHistoWithError()
#            fitter.Reset()
#    print("With systematic uncertainty, b =",b_hist_err.GetBinContent(1),"+-",b_hist_err.GetBinError(1))
    return y_fitted_hist,x_predicted_hist


def getPOTFromFile(filename):
    metatree = ROOT.TChain("Meta")
    if metatree.Add(filename,-1):
        return ROOT.PlotUtils.POTCounter().getPOTfromTChain(metatree)
    else:
        return None

def GetPOTScale(data_path,mc_path): # This is to correct for the fact that the mc and data have different simulated numbers of target protons in the neutrino maker
    pots = [None,None]
    for i,t in enumerate(["data","mc"]):
        path = [data_path,mc_path][i]
        try:
            pots[i]= getPOTFromFile(path) #or getPOT(playlist,t,ntuple_tag)
            print("I'm here")
        except KeyError:
            pots[i]=None
    pot_scale = pots[0]/pots[1] if pots.count(None) == 0 else 1.0
    print("POT Scale:",pot_scale, "Data POT:",pots[0],"Sim POT:",pots[1])
    return pot_scale

playlist = AnalysisConfig.playlist
subtractedDataPath = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_data"+str(playlist)+"_subtracted_collab1_fspline.root"
migrationPath = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_mc"+str(playlist)+"_collab1_fspline.root"
efficiencyPath = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/"+str(playlist)+"_calculatedEfficiency.root"
Eel = Variable1D("Eel",subtractedDataPath)
IUE = Variable1D("InlineUpstream_Energy",subtractedDataPath,skipFirst = True)
pion_efficiency = Variable1D("pion_efficiency",efficiencyPath,isEfficiency = True)
t_efficiency = Variable1D("t_efficiency",efficiencyPath,isEfficiency = True)


pion_migration = MigrationMatrix("ee_vs_pionE",migrationPath,tag= True)
pion_migration.hist.AddMissingErrorBandsAndFillWithCV(Eel.hist)
t_migration = MigrationMatrix("iue_vs_NCDt",migrationPath,tag= False,skipFirstX = True)
t_migration.hist.AddMissingErrorBandsAndFillWithCV(IUE.hist)


print("t_migration=",t_migration.values)

migrationFile = ROOT.TFile.Open(migrationPath,"READ")
PiZeroE_NCDiff_dist = migrationFile.PiZeroE_NCD_NCDiff.Clone()
PiZeroE_NCDiff_dist.AddMissingErrorBandsAndFillWithCV(Eel.hist)

t_NCDiff_dist = migrationFile.tDef_NCdiff_NCDiff.Clone()
t_NCDiff_dist.AddMissingErrorBandsAndFillWithCV(IUE.hist)

true_pionE = migrationFile.true_Pi0E_NCD.Clone()
true_pionE.AddMissingErrorBandsAndFillWithCV(Eel.hist)

true_t = migrationFile.true_t_NCD.Clone()
true_t.AddMissingErrorBandsAndFillWithCV(IUE.hist)

data_path = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/kin_dist_data"+str(playlist)+"_collab1_fspline.root"

pot_scale = GetPOTScale(data_path,migrationPath)
PiZeroE_NCDiff_dist.Scale(pot_scale)
t_NCDiff_dist.Scale(pot_scale)

true_pionE.Scale(pot_scale)
true_t.Scale(pot_scale)

pion_recovered_hist, Eel_matrixpredicted_hist,sqrt_diag_cov,correlation_hist,chi2,threshold,refold_pizeroE_hist = MatrixTruthRecovery(Eel,pion_migration,"Eel","pionE",PiZeroE_NCDiff_dist)

t_recovered_hist, IUE_matrixpredicted_hist,t_sqrt_diag_cov,t_correlation_hist,chi2_t,threshold_t,refold_t_hist = MatrixTruthRecovery(IUE,t_migration,"IUE","t",t_NCDiff_dist)

t_fitted_hist, IUE_predicted_hist = ExponentialTruthFit(IUE,t_migration,t_efficiency,"IUE","t")
t_fitted_hist.Print("All")

'''Eel_chi2 = HistCalChi2(pion_fitted_hist,pion_recovered_hist)
print("Agreement Chi2s:"Eel:",str(Eel_chi2))'''

#outPath = "/minerva/data/users/nalex/nu_e/Nimmy_04_18_2024_nx_unfolded.root"
outPath = "/exp/minerva/data/users/nalex/nu_e/ROOTFILES/NCDiff/"+str(playlist)+"_unfolded.root"
outFile = ROOT.TFile.Open(outPath,"RECREATE")
pion_recovered_hist.Write()
Eel_matrixpredicted_hist.Write()
t_fitted_hist.Write()
IUE_predicted_hist.Write()
t_recovered_hist.Write()
IUE_matrixpredicted_hist.Write()

outFile.Close()


pion_canvas = ROOT.TCanvas("c2","c2",1600,1200)
pion_recovered_err = pion_recovered_hist.GetCVHistoWithError()
pion_recovered_err.Scale(1,"width")
pion_recovered_err.SetMarkerStyle(21)
pion_recovered_err.SetMarkerColor(4)
pion_recovered_err.SetMarkerSize(2)
pion_recovered_err.SetLineWidth(2)
pion_recovered_err.SetLineColor(4)
pion_recovered_err.GetXaxis().SetTitle("Recovered Pion Energy (GeV)")

truePiZeroE = true_pionE.GetCVHistoWithError()
truePiZeroE.Scale(1,"width")
truePiZeroE.SetMarkerStyle(21)
truePiZeroE.SetMarkerColor(20)
truePiZeroE.SetMarkerSize(2)
truePiZeroE.SetLineWidth(2)
truePiZeroE.SetLineColor(20)
truePiZeroE.GetXaxis().SetTitle("True Pion Energy (GeV)")
truePiZeroE.SetTitle("truepiZeroE, efficiency denominator")


PiZeroE_NCDiff_err = PiZeroE_NCDiff_dist.GetCVHistoWithError()
PiZeroE_NCDiff_err.Scale(1,"width")
PiZeroE_NCDiff_err.SetMarkerStyle(21)
PiZeroE_NCDiff_err.SetMarkerColor(8)
PiZeroE_NCDiff_err.SetMarkerSize(2)
PiZeroE_NCDiff_err.SetLineWidth(2)
PiZeroE_NCDiff_err.SetLineColor(8)
PiZeroE_NCDiff_err.GetXaxis().SetTitle("Pion Energy (GeV)")
PiZeroE_NCDiff_err.SetTitle("PiZeroE_NCDiff, efficiency numerator")

pion_recovered_err.Draw("MIN0 E1")
PiZeroE_NCDiff_err.Draw("MIN0 E1 SAME")
#truePiZeroE.Draw("MIN0 E1 SAME")
legend = ROOT.gPad.BuildLegend(0.45,0.7,0.85,0.9)
legend.SetTextSize(0.03)
legend.SetBorderSize(0)
pion_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pion_recovered_"+str(playlist)+".png","png")

pion_canvas.SetLogy()
pion_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pion_recovered_"+str(playlist)+"_log.png","png")

#*******************************************************

t_canvas = ROOT.TCanvas("c2","c2",1600,1200)
t_recovered_err = t_recovered_hist.GetCVHistoWithError()
t_recovered_err.Scale(1,"width")
t_recovered_err.SetMarkerStyle(21)
t_recovered_err.SetMarkerColor(4)
t_recovered_err.SetMarkerSize(2)
t_recovered_err.SetLineWidth(2)
t_recovered_err.SetLineColor(4)
t_recovered_err.GetXaxis().SetTitle("Recovered t (MeV)")


t_fitted_err = t_fitted_hist.GetCVHistoWithError()
t_fitted_err.SetMarkerStyle(21)
t_fitted_err.SetMarkerColor(2)
t_fitted_err.SetLineColor(46)
t_fitted_err.SetMaximum(round(t_recovered_hist.GetMaximum()*1.25,-2))
t_fitted_err.GetXaxis().SetTitle("|t| (GeV/c)^2")


truet = true_t.GetCVHistoWithError()
truet.Scale(1,"width")
truet.SetMarkerStyle(21)
truet.SetMarkerColor(20)
truet.SetMarkerSize(2)
truet.SetLineWidth(2)
truet.SetLineColor(20)
truet.GetXaxis().SetTitle("True t (MeV)")
truet.SetTitle("true t, efficiency denominator")


t_NCDiff_err = t_NCDiff_dist.GetCVHistoWithError()
t_NCDiff_err.Scale(1,"width")
t_NCDiff_err.SetMarkerStyle(21)
t_NCDiff_err.SetMarkerColor(8)
t_NCDiff_err.SetMarkerSize(2)
t_NCDiff_err.SetLineWidth(2)
t_NCDiff_err.SetLineColor(8)
t_NCDiff_err.GetXaxis().SetTitle("t (MeV)")
t_NCDiff_err.SetTitle("t_NCDiff, efficiency numerator")

t_recovered_err.Draw("MIN0 E1")
t_fitted_err.Draw("MIN0 E1 SAME")
t_NCDiff_err.Draw("MIN0 E1 SAME")
#truet.Draw("MIN0 E1 SAME")
legend = ROOT.gPad.BuildLegend(0.45,0.7,0.85,0.9)
legend.SetTextSize(0.03)
legend.SetBorderSize(0)
t_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_recovered_"+str(playlist)+".png","png")

t_canvas.SetLogy()
t_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_recovered_"+str(playlist)+"_log.png","png")


#*******************************************************


pion_fit_accuracy_canvas = ROOT.TCanvas("c4","c4",1600,1200)
Eel_matrixpredicted_err = Eel_matrixpredicted_hist.GetCVHistoWithError()
Eel_matrixpredicted_err.Scale(1,"width")
Eel_matrixpredicted_err.SetMarkerStyle(21)
Eel_matrixpredicted_err.SetMarkerColor(2)
Eel_matrixpredicted_err.SetLineColor(2)
Eel_matrixpredicted_err.SetMarkerSize(2)
Eel_matrixpredicted_err.SetLineWidth(2)
Eel_matrixpredicted_err.SetTitle("Refolded obtained pionE (GeV)")

Eel_data_err = Eel.hist.GetCVHistoWithError()
Eel_data_err.Scale(1,"width")
Eel_data_err.SetMarkerStyle(21)
Eel_data_err.SetMarkerColor(8)
Eel_data_err.SetLineColor(8)
Eel_data_err.SetMarkerSize(2)
Eel_data_err.SetLineWidth(2)
Eel_data_err.GetXaxis().SetTitleSize(0.04)
Eel_data_err.GetXaxis().SetTitle("Subtracted Electron Cone Energy (GeV)")


refold_pizeroE_err = refold_pizeroE_hist.GetCVHistoWithError()
refold_pizeroE_err.Scale(1,"width")
refold_pizeroE_err.SetMarkerStyle(21)
refold_pizeroE_err.SetMarkerColor(4)
refold_pizeroE_err.SetLineColor(4)
refold_pizeroE_err.SetMarkerSize(2)
refold_pizeroE_err.SetLineWidth(2)
refold_pizeroE_err.GetXaxis().SetTitleSize(0.04)
refold_pizeroE_err.GetXaxis().SetTitle("Refolded PiZeroE_NCDiff from mc(GeV)")


Eel_data_err.Draw("MIN0 E1")
Eel_matrixpredicted_err.Draw("SAME MIN0 E1")
refold_pizeroE_err.Draw("SAME MIN0 E1")
legend = ROOT.gPad.BuildLegend(0.35,0.7,0.85,0.85)
legend.SetTextSize(0.03)
pion_fit_accuracy_canvas.SetTitle("Accuracy")
pion_fit_accuracy_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pion_accuracy_"+str(playlist)+".png","png")


pion_fit_accuracy_canvas.SetLogy()
pion_fit_accuracy_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pion_accuracy_"+str(playlist)+"_log.png","png")

#************************************************


t_fit_accuracy_canvas = ROOT.TCanvas("c4","c4",1600,1200)
IUE_matrixpredicted_err = IUE_matrixpredicted_hist.GetCVHistoWithError()
IUE_matrixpredicted_err.Scale(1,"width")
IUE_matrixpredicted_err.SetMarkerStyle(21)
IUE_matrixpredicted_err.SetMarkerColor(2)
IUE_matrixpredicted_err.SetLineColor(2)
IUE_matrixpredicted_err.SetMarkerSize(2)
IUE_matrixpredicted_err.SetLineWidth(2)
IUE_matrixpredicted_err.SetTitle("Refolded obtained t (GeV/c)")

IUE_data_err = IUE.hist.GetCVHistoWithError()
IUE_data_err.Scale(1,"width")
IUE_data_err.SetMarkerStyle(21)
IUE_data_err.SetMarkerColor(8)
IUE_data_err.SetLineColor(8)
IUE_data_err.SetMarkerSize(2)
IUE_data_err.SetLineWidth(2)
IUE_data_err.GetXaxis().SetTitleSize(0.04)
IUE_data_err.GetXaxis().SetTitle("Subtracted IUE (GeV/c)")


refold_t_err = refold_t_hist.GetCVHistoWithError()
refold_t_err.Scale(1,"width")
refold_t_err.SetMarkerStyle(21)
refold_t_err.SetMarkerColor(4)
refold_t_err.SetLineColor(4)
refold_t_err.SetMarkerSize(2)
refold_t_err.SetLineWidth(2)
refold_t_err.GetXaxis().SetTitleSize(0.04)
refold_t_err.GetXaxis().SetTitle("Refolded t_NCDiff from mc(GeV/c)")


IUE_data_err.Draw("MIN0 E1")
IUE_matrixpredicted_err.Draw("SAME MIN0 E1")
refold_t_err.Draw("SAME MIN0 E1")
legend = ROOT.gPad.BuildLegend(0.35,0.7,0.85,0.85)
legend.SetTextSize(0.03)
t_fit_accuracy_canvas.SetTitle("Accuracy")
t_fit_accuracy_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_accuracy_"+str(playlist)+".png","png")


t_fit_accuracy_canvas.SetLogy()
t_fit_accuracy_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_accuracy_"+str(playlist)+"_log.png","png")



#************************************************
pion_Eel_comp_canvas = ROOT.TCanvas("c4","c4",1600,1200)
pion_recovered_err.Draw("MIN0 E1")
Eel_matrixpredicted_err.Draw("SAME MIN0 E1 ")
legend =ROOT.gPad.BuildLegend(0.45,0.6,0.85,0.8)
legend.SetTextSize(0.03)
pion_Eel_comp_canvas.SetTitle("Comparison")
pion_Eel_comp_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pion_Eel_comparison_"+str(playlist)+".png","png")

pion_Eel_comp_canvas.SetLogy()
pion_Eel_comp_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/pion_Eel_comparison_"+str(playlist)+"_log.png","png")



#####################################################################

t_IUE_comp_canvas = ROOT.TCanvas("c4","c4",1600,1200)
t_recovered_err.Draw("MIN0 E1")
IUE_matrixpredicted_err.Draw("SAME MIN0 E1 ")
legend =ROOT.gPad.BuildLegend(0.45,0.6,0.85,0.8)
legend.SetTextSize(0.03)
t_IUE_comp_canvas.SetTitle("Comparison")
t_IUE_comp_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_IUE_comparison_"+str(playlist)+".png","png")

t_IUE_comp_canvas.SetLogy()
t_IUE_comp_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/t_IUE_comparison_"+str(playlist)+"_log.png","png")





####################################################################

sqrt_diag_cov_canvas = ROOT.TCanvas("c4","c4",1600,1200)
sqrt_diag_cov = sqrt_diag_cov#.GetCVHistoWithError()
#sqrt_diag_cov.Scale(1,"width")
sqrt_diag_cov.SetTitle(f"Threshold {threshold}, chi2 {chi2}")
sqrt_diag_cov.SetMarkerStyle(21)
sqrt_diag_cov.SetMarkerColor(9)
sqrt_diag_cov.SetLineColor(9)
sqrt_diag_cov.SetLineWidth(6)
sqrt_diag_cov.Draw("HIST")
title = ROOT.TLatex()
title.SetNDC()  # Use normalized device coordinates
title.SetTextSize(0.035)
title.DrawLatex(0.33, 0.94, f"Threshold {threshold}, chi2 {chi2:.3g}")
sqrt_diag_cov_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/sqrt_diag_cov_threshold_"+str(threshold)+"_"+str(playlist)+".png","png")


correlation_hist_canvas = ROOT.TCanvas("c4","c4",1600,1200)
correlation_hist = correlation_hist#.GetCVHistoWithError()
correlation_hist.SetTitle(f"Threshold {threshold}, chi2 {chi2:.3g}")
correlation_hist.SetMarkerStyle(21)
correlation_hist.SetMarkerColor(9)
correlation_hist.SetMinimum(-1)
correlation_hist.SetMaximum(1)
correlation_hist.SetLineColor(9)
#ROOT.gStyle.SetPalette(ROOT.kBird)
ROOT.gStyle.SetPalette(ROOT.kCubehelix)
correlation_hist.Draw("COLZ")
#ROOT.gPad.BuildLegend(0.45,0.4,0.85,0.6)
title = ROOT.TLatex()
title.SetNDC()  # Use normalized device coordinates
title.SetTextSize(0.035)
title.DrawLatex(0.33, 0.94, f"Threshold {threshold}, chi2 {chi2:.3g}") 

correlation_hist_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/correlation_hist_threshold_"+str(threshold)+"_"+str(playlist)+".png","png")

#**********************************************************************************

sqrt_diag_cov_canvas_t = ROOT.TCanvas("c4","c4",1600,1200)
sqrt_diag_cov_t = t_sqrt_diag_cov#.GetCVHistoWithError()
#sqrt_diag_cov.Scale(1,"width")
sqrt_diag_cov_t.SetTitle(f"Threshold {threshold_t}, chi2 {chi2_t}")
sqrt_diag_cov_t.SetMarkerStyle(21)
sqrt_diag_cov_t.SetMarkerColor(9)
sqrt_diag_cov_t.SetLineColor(9)
sqrt_diag_cov_t.SetLineWidth(6)
sqrt_diag_cov_t.Draw("HIST")
title = ROOT.TLatex()
title.SetNDC()  # Use normalized device coordinates
title.SetTextSize(0.035)
title.DrawLatex(0.33, 0.94, f"Threshold {threshold_t}, chi2 {chi2_t:.3g}")
sqrt_diag_cov_canvas_t.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/sqrt_diag_cov_t_threshold_"+str(threshold_t)+"_"+str(playlist)+".png","png")


correlation_hist_canvas_t = ROOT.TCanvas("c4","c4",1600,1200)
correlation_hist_t = t_correlation_hist#.GetCVHistoWithError()
correlation_hist_t.SetTitle(f"Threshold {threshold_t}, chi2 {chi2_t:.3g}")
correlation_hist_t.SetMarkerStyle(21)
correlation_hist_t.SetMarkerColor(9)
correlation_hist_t.SetMinimum(-1)
correlation_hist_t.SetMaximum(1)
correlation_hist_t.SetLineColor(9)
#ROOT.gStyle.SetPalette(ROOT.kBird)
ROOT.gStyle.SetPalette(ROOT.kCubehelix)
correlation_hist_t.Draw("COLZ")
#ROOT.gPad.BuildLegend(0.45,0.4,0.85,0.6)
title = ROOT.TLatex()
title.SetNDC()  # Use normalized device coordinates
title.SetTextSize(0.035)
title.DrawLatex(0.33, 0.94, f"Threshold {threshold_t}, chi2 {chi2_t:.3g}")

correlation_hist_canvas_t.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/correlation_hist_t_threshold_"+str(threshold_t)+"_"+str(playlist)+".png","png")


#**************************************************************************************


Unfolded_error_canvas = ROOT.TCanvas("c1","c1",1600,1200)
PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
PlotTools.MakeErrPlot(pion_recovered_hist)
PlotTools.MNVPLOTTER.axis_maximum = 0.2
Unfolded_error_canvas.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/UnfoldedpionE_error_"+str(playlist)+".png","png")

#***************************************************************************************



Unfolded_error_canvas_t = ROOT.TCanvas("c1","c1",1600,1200)
PlotTools.updatePlotterErrorGroup(CONSOLIDATED_ERROR_GROUPS)
PlotTools.MakeErrPlot(t_recovered_hist)
PlotTools.MNVPLOTTER.axis_maximum = 0.2
Unfolded_error_canvas_t.Print("/exp/minerva/data/users/nalex/nu_e/results/NCDiff/Unfoldedt_error_"+str(playlist)+".png","png")



