# Install script for directory: /exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators

# Set the install prefix
if(NOT DEFINED CMAKE_INSTALL_PREFIX)
  set(CMAKE_INSTALL_PREFIX "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt")
endif()
string(REGEX REPLACE "/$" "" CMAKE_INSTALL_PREFIX "${CMAKE_INSTALL_PREFIX}")

# Set the install configuration name.
if(NOT DEFINED CMAKE_INSTALL_CONFIG_NAME)
  if(BUILD_TYPE)
    string(REGEX REPLACE "^[^A-Za-z0-9_]+" ""
           CMAKE_INSTALL_CONFIG_NAME "${BUILD_TYPE}")
  else()
    set(CMAKE_INSTALL_CONFIG_NAME "Release")
  endif()
  message(STATUS "Install configuration: \"${CMAKE_INSTALL_CONFIG_NAME}\"")
endif()

# Set the component getting installed.
if(NOT CMAKE_INSTALL_COMPONENT)
  if(COMPONENT)
    message(STATUS "Install component: \"${COMPONENT}\"")
    set(CMAKE_INSTALL_COMPONENT "${COMPONENT}")
  else()
    set(CMAKE_INSTALL_COMPONENT)
  endif()
endif()

# Install shared libraries without execute permission?
if(NOT DEFINED CMAKE_INSTALL_SO_NO_EXE)
  set(CMAKE_INSTALL_SO_NO_EXE "0")
endif()

# Is this installation the result of a crosscompile?
if(NOT DEFINED CMAKE_CROSSCOMPILING)
  set(CMAKE_CROSSCOMPILING "FALSE")
endif()

# Set default install directory permissions.
if(NOT DEFINED CMAKE_OBJDUMP)
  set(CMAKE_OBJDUMP "/cvmfs/larsoft.opensciencegrid.org/spack-v0.22.0-fermi/opt/spack/linux-almalinux9-x86_64_v3/gcc-11.4.1/binutils-2.42-exh76ctar6d7u2dbwoflh74fapgrrkra/bin/objdump")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/calculators" TYPE FILE FILES
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/CaloCorrection.cxx"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/CCInclusiveCuts.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/CCInclusiveSignal.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/CCQE3DFitFunctions.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/CaloCorrection.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/LowRecoilFunctions.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/LowRecoilPionCuts.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/LowRecoilPionFunctions.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/MichelFunctions.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/MuonFunctions.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/ProtonKECutFunctions.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/RecoilEnergyFunctions.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/TruthFunctions.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/calculators/WeightFunctions.h"
    )
endif()

