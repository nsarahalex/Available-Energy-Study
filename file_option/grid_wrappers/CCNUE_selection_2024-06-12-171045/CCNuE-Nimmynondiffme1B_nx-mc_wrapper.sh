#!/bin/sh
cd $INPUT_TAR_DIR_LOCAL
source /cvmfs/larsoft.opensciencegrid.org/products/setup
setup root v6_22_06a -q e19:p383b:prof
export MINERVA_PREFIX=`pwd`/opt
pushd opt/bin
source setup.sh
popd
pushd CC-NuE-XSec
source setup_ccnue.sh NCDIF
popd
cd $CCNUEROOT/selection
export USER=$(whoami)
python eventSelection.py -p Nimmynondiffme1B_nx --grid --mc-only --ntuple_tag fspline --count 0 1  --output $CONDOR_DIR_HISTS --use-sideband Pi0 Diffractive Electron_Neutrino --truth --test &> $CONDOR_DIR_LOGS/CCNuE-Nimmynondiffme1B_nx-mc-${PROCESS}.log
EXITCODE=$?; [[ $EXITCODE = 1  ]] && rm -f $CONDOR_DIR_HISTS/*.root
exit $EXITCODE
