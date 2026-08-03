# Install script for directory: /exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils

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
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE FILE FILES "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/UnfoldUtilsDict.rootmap")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE FILE FILES "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/UnfoldUtils_rdict.pcm")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libUnfoldUtils.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libUnfoldUtils.so")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libUnfoldUtils.so"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib" TYPE SHARED_LIBRARY FILES "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/libUnfoldUtils.so")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libUnfoldUtils.so" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libUnfoldUtils.so")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libUnfoldUtils.so"
         OLD_RPATH "/cvmfs/larsoft.opensciencegrid.org/spack-v0.22.0-fermi/opt/spack/linux-almalinux9-x86_64_v3/gcc-12.2.0/root-6.28.12-hljl7gyomotoqht2uzvhnf73337jq67q/lib/root:/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/cvmfs/larsoft.opensciencegrid.org/spack-v0.22.0-fermi/opt/spack/linux-almalinux9-x86_64_v3/gcc-11.4.1/binutils-2.42-exh76ctar6d7u2dbwoflh74fapgrrkra/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/libUnfoldUtils.so")
    endif()
  endif()
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  EXECUTE_PROCESS( COMMAND /cvmfs/larsoft.opensciencegrid.org/spack-v0.22.0-fermi/opt/spack/linux-almalinux9-x86_64_v2/gcc-11.4.1/cmake-3.27.9-wjtfqw364p5ht46cu2rvpsjeopzdp3g2/bin/cmake -E create_symlink libUnfoldUtils.so /exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/lib/libUnfoldUtilsDict.so )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/MinervaUnfold" TYPE FILE FILES
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/MinervaUnfold/MnvResponse.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/MinervaUnfold/MnvUnfold.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/MinervaUnfold/UnfoldCovmxAsErrorBand.h"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/include/RooUnfold" TYPE FILE FILES
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfold.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfoldBayes.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfoldBinByBin.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfoldErrors.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfoldInvert.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfoldParms.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfoldResponse.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfoldSvd.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/RooUnfoldTUnfold.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/TSVDUnfold_local.h"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/UnfoldUtils/RooUnfold/matrix_mult_mt.h"
    )
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/cmake/UnfoldUtils/UnfoldUtilsTargets.cmake")
    file(DIFFERENT _cmake_export_file_changed FILES
         "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/cmake/UnfoldUtils/UnfoldUtilsTargets.cmake"
         "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/CMakeFiles/Export/30578c7ae80acd5d39514002c9b1bd6b/UnfoldUtilsTargets.cmake")
    if(_cmake_export_file_changed)
      file(GLOB _cmake_old_config_files "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/cmake/UnfoldUtils/UnfoldUtilsTargets-*.cmake")
      if(_cmake_old_config_files)
        string(REPLACE ";" ", " _cmake_old_config_files_text "${_cmake_old_config_files}")
        message(STATUS "Old export file \"$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/lib/cmake/UnfoldUtils/UnfoldUtilsTargets.cmake\" will be replaced.  Removing files [${_cmake_old_config_files_text}].")
        unset(_cmake_old_config_files_text)
        file(REMOVE ${_cmake_old_config_files})
      endif()
      unset(_cmake_old_config_files)
    endif()
    unset(_cmake_export_file_changed)
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/cmake/UnfoldUtils" TYPE FILE FILES "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/CMakeFiles/Export/30578c7ae80acd5d39514002c9b1bd6b/UnfoldUtilsTargets.cmake")
  if(CMAKE_INSTALL_CONFIG_NAME MATCHES "^([Rr][Ee][Ll][Ee][Aa][Ss][Ee])$")
    file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/cmake/UnfoldUtils" TYPE FILE FILES "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/CMakeFiles/Export/30578c7ae80acd5d39514002c9b1bd6b/UnfoldUtilsTargets-release.cmake")
  endif()
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/bin/TransWarpExtraction" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/bin/TransWarpExtraction")
    file(RPATH_CHECK
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/bin/TransWarpExtraction"
         RPATH "")
  endif()
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/bin" TYPE EXECUTABLE FILES "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/TransWarpExtraction")
  if(EXISTS "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/bin/TransWarpExtraction" AND
     NOT IS_SYMLINK "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/bin/TransWarpExtraction")
    file(RPATH_CHANGE
         FILE "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/bin/TransWarpExtraction"
         OLD_RPATH "/cvmfs/larsoft.opensciencegrid.org/spack-v0.22.0-fermi/opt/spack/linux-almalinux9-x86_64_v3/gcc-12.2.0/root-6.28.12-hljl7gyomotoqht2uzvhnf73337jq67q/lib/root:/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build:/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/lib:"
         NEW_RPATH "")
    if(CMAKE_INSTALL_DO_STRIP)
      execute_process(COMMAND "/cvmfs/larsoft.opensciencegrid.org/spack-v0.22.0-fermi/opt/spack/linux-almalinux9-x86_64_v3/gcc-11.4.1/binutils-2.42-exh76ctar6d7u2dbwoflh74fapgrrkra/bin/strip" "$ENV{DESTDIR}${CMAKE_INSTALL_PREFIX}/bin/TransWarpExtraction")
    endif()
  endif()
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/bin" TYPE FILE FILES "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/setup_UnfoldUtils.sh")
endif()

if(CMAKE_INSTALL_COMPONENT STREQUAL "Unspecified" OR NOT CMAKE_INSTALL_COMPONENT)
  file(INSTALL DESTINATION "${CMAKE_INSTALL_PREFIX}/lib/cmake/UnfoldUtils" TYPE FILE FILES
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/UnfoldUtilsConfig.cmake"
    "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/UnfoldUtilsConfigVersion.cmake"
    )
endif()

if(CMAKE_INSTALL_COMPONENT)
  set(CMAKE_INSTALL_MANIFEST "install_manifest_${CMAKE_INSTALL_COMPONENT}.txt")
else()
  set(CMAKE_INSTALL_MANIFEST "install_manifest.txt")
endif()

string(REPLACE ";" "\n" CMAKE_INSTALL_MANIFEST_CONTENT
       "${CMAKE_INSTALL_MANIFEST_FILES}")
file(WRITE "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/opt/buildMAT-MINERvA/UnfoldUtils-prefix/src/UnfoldUtils-build/${CMAKE_INSTALL_MANIFEST}"
     "${CMAKE_INSTALL_MANIFEST_CONTENT}")
