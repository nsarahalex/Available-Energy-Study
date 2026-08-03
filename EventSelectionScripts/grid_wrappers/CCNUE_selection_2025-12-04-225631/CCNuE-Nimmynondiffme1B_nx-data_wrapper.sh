#!/bin/sh
cd $CONDOR_DIR_INPUT
source /cvmfs/larsoft.opensciencegrid.org/spack-v0.22.0-fermi/setup-env.sh
spack load root@6.28.12 arch=linux-almalinux9-x86_64_v3
spack load cmake@3.27.9%gcc@11.4.1 arch=linux-almalinux9-x86_64_v2
spack load gcc
spack load python@3.9.15
spack load ifdhc-config@2.6.20%gcc@11.4.1 arch=linux-almalinux9-x86_64_v2
spack load py-numpy@1.24.3%gcc@12.2.0
tar -xvzf nalex-CCNUE_selection_2025-12-04-225631.tar.gz
echo Prefix = $(pwd)
export MINERVA_PREFIX=$(pwd)/CC-NuE-XSec/opt
echo MINERVA_PREFIX=$(pwd)/CC-NuE-XSec/opt
pushd CC-NuE-XSec/opt/bin
echo opt/bin
source setup.sh
popd
pushd CC-NuE-XSec
echo CC-NuE-XSec
source setup_ncdiff.sh NCDiff
export LD_LIBRARY_PATH=${ROOTSYS}/lib/root:${LD_LIBRARY_PATH}
popd
cd $CCNUEROOT/selection
export USER=$(whoami)
python eventSelection.py -p Nimmynondiffme1B_nx --grid --data-only --ntuple_tag fspline --count 0 1000  --output $CONDOR_DIR_HISTS --use-sideband Pi0 Coherent Electron_Neutrino Nu_mu_Sideexiting --truth --unweighted &> $CONDOR_DIR_LOGS/CCNuE-Nimmynondiffme1B_nx-data-${PROCESS}.log
exit $?
