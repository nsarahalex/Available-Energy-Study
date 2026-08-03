#!/bin/sh
cd $CONDOR_DIR_INPUT
source /cvmfs/larsoft.opensciencegrid.org/spack-v0.22.0-fermi/setup-env.sh
spack load root@6.28.12 arch=linux-almalinux9-x86_64_v3
spack load cmake@3.27.9%gcc@11.4.1 arch=linux-almalinux9-x86_64_v2
spack load gcc
spack load python@3.9.15
spack load ifdhc-config@2.6.20%gcc@11.4.1 arch=linux-almalinux9-x86_64_v2
spack load py-numpy@1.24.3%gcc@12.2.0
tar -xvzf nalex-Eavail_selection_2026-01-27-132447.tar.gz
echo Prefix = $(pwd)
export MINERVA_PREFIX=$(pwd)/Eavail_AL9/opt
echo MINERVA_PREFIX=$(pwd)/Eavail_AL9/opt
pushd Eavail_AL9/opt/bin
echo opt/bin
source setup.sh
popd
pushd Eavail_AL9
echo Eavail_AL9
source setup_eavail.sh Eavail_study
export LD_LIBRARY_PATH=${ROOTSYS}/lib/root:${LD_LIBRARY_PATH}
popd
cd $CCNUEROOT/selection
export USER=$(whoami)
python eventSelection.py -p p6_6I_nx --grid --data-only --ntuple_tag MAD --count 0 1000  --output $CONDOR_DIR_HISTS --use-sideband Diffractive Electron_Neutrino Pi0_muonexits Pi0 --truth --unweighted &> $CONDOR_DIR_LOGS/Eavail-p6_6I_nx-data-${PROCESS}.log
exit $?
