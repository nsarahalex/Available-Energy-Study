#!/bin/sh
cd $INPUT_TAR_DIR_LOCAL
pwd
source /cvmfs/larsoft.opensciencegrid.org/products/setup
setup root v6_22_06a -q e19:p383b:prof
echo PLOTUTILSROOT = $PLOTUTILSROOT 
export MINERVA_PREFIX=`pwd`/opt
echo MINERVA_PREFIX= $MINERVA_PREFIX
pushd opt/bin
pwd
ls
source setup.sh
echo PLOTUTILSROOT2 = $PLOTUTILSROOT 
popd
pushd Eavail
pwd
ls
source setup_Eavail.sh Eavail_study
echo PLOTUTILSROOT3 = $PLOTUTILSROOT 
popd
cd $CCNUEROOT/selection
export USER=$(whoami)
python eventSelection.py -p Primenondiffme6A_nx --grid --data-only --ntuple_tag fspline --count 0 1000  --output $CONDOR_DIR_HISTS --use-sideband Diffractive Electron_Neutrino Pi0 --truth --unweighted --test &> $CONDOR_DIR_LOGS/Eavail-Primenondiffme6A_nx-data-${PROCESS}.log
EXITCODE=$?; [[ $EXITCODE = 1  ]] && rm -f $CONDOR_DIR_HISTS/*.root
exit $EXITCODE
