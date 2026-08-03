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
python eventSelection.py -p p6_5A_nx --grid --mc-only --ntuple_tag MAD --count 0 1  --output $CONDOR_DIR_HISTS --use-sideband Diffractive Electron_Neutrino --truth --unweighted --test --auth-methods=token,proxy &> $CONDOR_DIR_LOGS/Eavail-p6_5A_nx-mc-${PROCESS}.log
EXITCODE=$?; [[ $EXITCODE = 1  ]] && rm -f $CONDOR_DIR_HISTS/*.root
exit $EXITCODE
