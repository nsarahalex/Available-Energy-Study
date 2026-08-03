#!/bin/sh
cd $INPUT_TAR_DIR_LOCAL
source /cvmfs/larsoft.opensciencegrid.org/products/setup
setup root v6_22_06a -q e19:p383b:prof
echo PLOTUTILSROOT = $PLOTUTILSROOT 
export MINERVA_PREFIX=`pwd`/opt
echo MINERVA_PREFIX= $MINERVA_PREFIX
pushd opt/bin
source setup.sh
echo PLOTUTILSROOT2 = $PLOTUTILSROOT 
popd
pushd NCCoh-X-Sec
source setup_nccoh.sh NCCoh
echo PLOTUTILSROOT3 = $PLOTUTILSROOT 
popd
cd $CCNUEROOT/selection
export USER=$(whoami)
python eventSelection.py -p Nimmynondiffme6A_nx --grid --mc-only --ntuple_tag fspline --count 0 1  --output $CONDOR_DIR_HISTS --use-sideband Pi0 Diffractive Electron_Neutrino --truth &> $CONDOR_DIR_LOGS/CCNuE-Nimmynondiffme6A_nx-mc-${PROCESS}.log
EXITCODE=$?; [[ $EXITCODE = 1  ]] && rm -f $CONDOR_DIR_HISTS/*.root
exit $EXITCODE
