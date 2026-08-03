// Do NOT change. Changes will be lost next time file is generated

#define R__DICTIONARY_FILENAME MATmIMINERvA
#define R__NO_DEPRECATION

/*******************************************************************/
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <assert.h>
#define G__DICTIONARY
#include "ROOT/RConfig.hxx"
#include "TClass.h"
#include "TDictAttributeMap.h"
#include "TInterpreter.h"
#include "TROOT.h"
#include "TBuffer.h"
#include "TMemberInspector.h"
#include "TInterpreter.h"
#include "TVirtualMutex.h"
#include "TError.h"

#ifndef G__ROOT
#define G__ROOT
#endif

#include "RtypesImp.h"
#include "TIsAProxy.h"
#include "TFileMergeInfo.h"
#include <algorithm>
#include "TCollectionProxyInfo.h"
/*******************************************************************/

#include "TDataMember.h"

// Header files passed as explicit arguments
#include "/exp/minerva/app/users/nalex/nccoh/Eavail_AL9/MAT_AL9/MAT-MINERvA/dict/MAT-MINERvADict.h"

// Header files passed via #pragma extra_include

// The generated code does not explicitly qualify STL entities
namespace std {} using namespace std;

namespace ROOT {
   static TClass *PlotUtilscLcLweightRPA_Dictionary();
   static void PlotUtilscLcLweightRPA_TClassManip(TClass*);
   static void delete_PlotUtilscLcLweightRPA(void *p);
   static void deleteArray_PlotUtilscLcLweightRPA(void *p);
   static void destruct_PlotUtilscLcLweightRPA(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::weightRPA*)
   {
      ::PlotUtils::weightRPA *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::weightRPA));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::weightRPA", "weightRPA.h", 46,
                  typeid(::PlotUtils::weightRPA), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLweightRPA_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::weightRPA) );
      instance.SetDelete(&delete_PlotUtilscLcLweightRPA);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLweightRPA);
      instance.SetDestructor(&destruct_PlotUtilscLcLweightRPA);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::weightRPA*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::weightRPA*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weightRPA*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLweightRPA_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weightRPA*>(nullptr))->GetClass();
      PlotUtilscLcLweightRPA_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLweightRPA_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   static TClass *PlotUtilscLcLweight_2p2h_Dictionary();
   static void PlotUtilscLcLweight_2p2h_TClassManip(TClass*);
   static void delete_PlotUtilscLcLweight_2p2h(void *p);
   static void deleteArray_PlotUtilscLcLweight_2p2h(void *p);
   static void destruct_PlotUtilscLcLweight_2p2h(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::weight_2p2h*)
   {
      ::PlotUtils::weight_2p2h *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::weight_2p2h));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::weight_2p2h", "weight_2p2h.h", 20,
                  typeid(::PlotUtils::weight_2p2h), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLweight_2p2h_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::weight_2p2h) );
      instance.SetDelete(&delete_PlotUtilscLcLweight_2p2h);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLweight_2p2h);
      instance.SetDestructor(&destruct_PlotUtilscLcLweight_2p2h);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::weight_2p2h*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::weight_2p2h*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weight_2p2h*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLweight_2p2h_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weight_2p2h*>(nullptr))->GetClass();
      PlotUtilscLcLweight_2p2h_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLweight_2p2h_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   static TClass *PlotUtilscLcLweightLowQ2Pi_Dictionary();
   static void PlotUtilscLcLweightLowQ2Pi_TClassManip(TClass*);
   static void *new_PlotUtilscLcLweightLowQ2Pi(void *p = nullptr);
   static void *newArray_PlotUtilscLcLweightLowQ2Pi(Long_t size, void *p);
   static void delete_PlotUtilscLcLweightLowQ2Pi(void *p);
   static void deleteArray_PlotUtilscLcLweightLowQ2Pi(void *p);
   static void destruct_PlotUtilscLcLweightLowQ2Pi(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::weightLowQ2Pi*)
   {
      ::PlotUtils::weightLowQ2Pi *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::weightLowQ2Pi));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::weightLowQ2Pi", "weightLowQ2Pi.h", 18,
                  typeid(::PlotUtils::weightLowQ2Pi), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLweightLowQ2Pi_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::weightLowQ2Pi) );
      instance.SetNew(&new_PlotUtilscLcLweightLowQ2Pi);
      instance.SetNewArray(&newArray_PlotUtilscLcLweightLowQ2Pi);
      instance.SetDelete(&delete_PlotUtilscLcLweightLowQ2Pi);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLweightLowQ2Pi);
      instance.SetDestructor(&destruct_PlotUtilscLcLweightLowQ2Pi);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::weightLowQ2Pi*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::weightLowQ2Pi*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weightLowQ2Pi*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLweightLowQ2Pi_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weightLowQ2Pi*>(nullptr))->GetClass();
      PlotUtilscLcLweightLowQ2Pi_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLweightLowQ2Pi_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   static TClass *PlotUtilscLcLweightDIS_Dictionary();
   static void PlotUtilscLcLweightDIS_TClassManip(TClass*);
   static void delete_PlotUtilscLcLweightDIS(void *p);
   static void deleteArray_PlotUtilscLcLweightDIS(void *p);
   static void destruct_PlotUtilscLcLweightDIS(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::weightDIS*)
   {
      ::PlotUtils::weightDIS *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::weightDIS));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::weightDIS", "weightDIS.h", 27,
                  typeid(::PlotUtils::weightDIS), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLweightDIS_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::weightDIS) );
      instance.SetDelete(&delete_PlotUtilscLcLweightDIS);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLweightDIS);
      instance.SetDestructor(&destruct_PlotUtilscLcLweightDIS);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::weightDIS*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::weightDIS*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weightDIS*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLweightDIS_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weightDIS*>(nullptr))->GetClass();
      PlotUtilscLcLweightDIS_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLweightDIS_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   static TClass *PlotUtilscLcLweightZExp_Dictionary();
   static void PlotUtilscLcLweightZExp_TClassManip(TClass*);
   static void delete_PlotUtilscLcLweightZExp(void *p);
   static void deleteArray_PlotUtilscLcLweightZExp(void *p);
   static void destruct_PlotUtilscLcLweightZExp(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::weightZExp*)
   {
      ::PlotUtils::weightZExp *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::weightZExp));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::weightZExp", "weightZExp.h", 28,
                  typeid(::PlotUtils::weightZExp), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLweightZExp_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::weightZExp) );
      instance.SetDelete(&delete_PlotUtilscLcLweightZExp);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLweightZExp);
      instance.SetDestructor(&destruct_PlotUtilscLcLweightZExp);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::weightZExp*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::weightZExp*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weightZExp*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLweightZExp_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::weightZExp*>(nullptr))->GetClass();
      PlotUtilscLcLweightZExp_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLweightZExp_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   static TClass *PlotUtilscLcLTargetUtils_Dictionary();
   static void PlotUtilscLcLTargetUtils_TClassManip(TClass*);
   static void *new_PlotUtilscLcLTargetUtils(void *p = nullptr);
   static void *newArray_PlotUtilscLcLTargetUtils(Long_t size, void *p);
   static void delete_PlotUtilscLcLTargetUtils(void *p);
   static void deleteArray_PlotUtilscLcLTargetUtils(void *p);
   static void destruct_PlotUtilscLcLTargetUtils(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::TargetUtils*)
   {
      ::PlotUtils::TargetUtils *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::TargetUtils));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::TargetUtils", "utilities/TargetUtils.h", 379,
                  typeid(::PlotUtils::TargetUtils), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLTargetUtils_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::TargetUtils) );
      instance.SetNew(&new_PlotUtilscLcLTargetUtils);
      instance.SetNewArray(&newArray_PlotUtilscLcLTargetUtils);
      instance.SetDelete(&delete_PlotUtilscLcLTargetUtils);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLTargetUtils);
      instance.SetDestructor(&destruct_PlotUtilscLcLTargetUtils);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::TargetUtils*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::TargetUtils*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::TargetUtils*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLTargetUtils_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::TargetUtils*>(nullptr))->GetClass();
      PlotUtilscLcLTargetUtils_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLTargetUtils_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   static TClass *PlotUtilscLcLMinervaUniverse_Dictionary();
   static void PlotUtilscLcLMinervaUniverse_TClassManip(TClass*);
   static void *new_PlotUtilscLcLMinervaUniverse(void *p = nullptr);
   static void *newArray_PlotUtilscLcLMinervaUniverse(Long_t size, void *p);
   static void delete_PlotUtilscLcLMinervaUniverse(void *p);
   static void deleteArray_PlotUtilscLcLMinervaUniverse(void *p);
   static void destruct_PlotUtilscLcLMinervaUniverse(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::MinervaUniverse*)
   {
      ::PlotUtils::MinervaUniverse *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::MinervaUniverse));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::MinervaUniverse", "MinervaUniverse.h", 22,
                  typeid(::PlotUtils::MinervaUniverse), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLMinervaUniverse_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::MinervaUniverse) );
      instance.SetNew(&new_PlotUtilscLcLMinervaUniverse);
      instance.SetNewArray(&newArray_PlotUtilscLcLMinervaUniverse);
      instance.SetDelete(&delete_PlotUtilscLcLMinervaUniverse);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLMinervaUniverse);
      instance.SetDestructor(&destruct_PlotUtilscLcLMinervaUniverse);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::MinervaUniverse*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::MinervaUniverse*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::MinervaUniverse*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLMinervaUniverse_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::MinervaUniverse*>(nullptr))->GetClass();
      PlotUtilscLcLMinervaUniverse_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLMinervaUniverse_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   static TClass *PlotUtilscLcLHyperDimLinearizer_Dictionary();
   static void PlotUtilscLcLHyperDimLinearizer_TClassManip(TClass*);
   static void delete_PlotUtilscLcLHyperDimLinearizer(void *p);
   static void deleteArray_PlotUtilscLcLHyperDimLinearizer(void *p);
   static void destruct_PlotUtilscLcLHyperDimLinearizer(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::HyperDimLinearizer*)
   {
      ::PlotUtils::HyperDimLinearizer *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::HyperDimLinearizer));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::HyperDimLinearizer", "HyperDimLinearizer.h", 9,
                  typeid(::PlotUtils::HyperDimLinearizer), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLHyperDimLinearizer_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::HyperDimLinearizer) );
      instance.SetDelete(&delete_PlotUtilscLcLHyperDimLinearizer);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLHyperDimLinearizer);
      instance.SetDestructor(&destruct_PlotUtilscLcLHyperDimLinearizer);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::HyperDimLinearizer*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::HyperDimLinearizer*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::HyperDimLinearizer*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLHyperDimLinearizer_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::HyperDimLinearizer*>(nullptr))->GetClass();
      PlotUtilscLcLHyperDimLinearizer_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLHyperDimLinearizer_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   static TClass *PlotUtilscLcLPOTCounter_Dictionary();
   static void PlotUtilscLcLPOTCounter_TClassManip(TClass*);
   static void *new_PlotUtilscLcLPOTCounter(void *p = nullptr);
   static void *newArray_PlotUtilscLcLPOTCounter(Long_t size, void *p);
   static void delete_PlotUtilscLcLPOTCounter(void *p);
   static void deleteArray_PlotUtilscLcLPOTCounter(void *p);
   static void destruct_PlotUtilscLcLPOTCounter(void *p);

   // Function generating the singleton type initializer
   static TGenericClassInfo *GenerateInitInstanceLocal(const ::PlotUtils::POTCounter*)
   {
      ::PlotUtils::POTCounter *ptr = nullptr;
      static ::TVirtualIsAProxy* isa_proxy = new ::TIsAProxy(typeid(::PlotUtils::POTCounter));
      static ::ROOT::TGenericClassInfo 
         instance("PlotUtils::POTCounter", "POTCounter.h", 38,
                  typeid(::PlotUtils::POTCounter), ::ROOT::Internal::DefineBehavior(ptr, ptr),
                  &PlotUtilscLcLPOTCounter_Dictionary, isa_proxy, 4,
                  sizeof(::PlotUtils::POTCounter) );
      instance.SetNew(&new_PlotUtilscLcLPOTCounter);
      instance.SetNewArray(&newArray_PlotUtilscLcLPOTCounter);
      instance.SetDelete(&delete_PlotUtilscLcLPOTCounter);
      instance.SetDeleteArray(&deleteArray_PlotUtilscLcLPOTCounter);
      instance.SetDestructor(&destruct_PlotUtilscLcLPOTCounter);
      return &instance;
   }
   TGenericClassInfo *GenerateInitInstance(const ::PlotUtils::POTCounter*)
   {
      return GenerateInitInstanceLocal(static_cast<::PlotUtils::POTCounter*>(nullptr));
   }
   // Static variable to force the class initialization
   static ::ROOT::TGenericClassInfo *_R__UNIQUE_DICT_(Init) = GenerateInitInstanceLocal(static_cast<const ::PlotUtils::POTCounter*>(nullptr)); R__UseDummy(_R__UNIQUE_DICT_(Init));

   // Dictionary for non-ClassDef classes
   static TClass *PlotUtilscLcLPOTCounter_Dictionary() {
      TClass* theClass =::ROOT::GenerateInitInstanceLocal(static_cast<const ::PlotUtils::POTCounter*>(nullptr))->GetClass();
      PlotUtilscLcLPOTCounter_TClassManip(theClass);
   return theClass;
   }

   static void PlotUtilscLcLPOTCounter_TClassManip(TClass* ){
   }

} // end of namespace ROOT

namespace ROOT {
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLweightRPA(void *p) {
      delete (static_cast<::PlotUtils::weightRPA*>(p));
   }
   static void deleteArray_PlotUtilscLcLweightRPA(void *p) {
      delete [] (static_cast<::PlotUtils::weightRPA*>(p));
   }
   static void destruct_PlotUtilscLcLweightRPA(void *p) {
      typedef ::PlotUtils::weightRPA current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::weightRPA

namespace ROOT {
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLweight_2p2h(void *p) {
      delete (static_cast<::PlotUtils::weight_2p2h*>(p));
   }
   static void deleteArray_PlotUtilscLcLweight_2p2h(void *p) {
      delete [] (static_cast<::PlotUtils::weight_2p2h*>(p));
   }
   static void destruct_PlotUtilscLcLweight_2p2h(void *p) {
      typedef ::PlotUtils::weight_2p2h current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::weight_2p2h

namespace ROOT {
   // Wrappers around operator new
   static void *new_PlotUtilscLcLweightLowQ2Pi(void *p) {
      return  p ? ::new((::ROOT::Internal::TOperatorNewHelper*)p) ::PlotUtils::weightLowQ2Pi : new ::PlotUtils::weightLowQ2Pi;
   }
   static void *newArray_PlotUtilscLcLweightLowQ2Pi(Long_t nElements, void *p) {
      return p ? ::new((::ROOT::Internal::TOperatorNewHelper*)p) ::PlotUtils::weightLowQ2Pi[nElements] : new ::PlotUtils::weightLowQ2Pi[nElements];
   }
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLweightLowQ2Pi(void *p) {
      delete (static_cast<::PlotUtils::weightLowQ2Pi*>(p));
   }
   static void deleteArray_PlotUtilscLcLweightLowQ2Pi(void *p) {
      delete [] (static_cast<::PlotUtils::weightLowQ2Pi*>(p));
   }
   static void destruct_PlotUtilscLcLweightLowQ2Pi(void *p) {
      typedef ::PlotUtils::weightLowQ2Pi current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::weightLowQ2Pi

namespace ROOT {
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLweightDIS(void *p) {
      delete (static_cast<::PlotUtils::weightDIS*>(p));
   }
   static void deleteArray_PlotUtilscLcLweightDIS(void *p) {
      delete [] (static_cast<::PlotUtils::weightDIS*>(p));
   }
   static void destruct_PlotUtilscLcLweightDIS(void *p) {
      typedef ::PlotUtils::weightDIS current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::weightDIS

namespace ROOT {
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLweightZExp(void *p) {
      delete (static_cast<::PlotUtils::weightZExp*>(p));
   }
   static void deleteArray_PlotUtilscLcLweightZExp(void *p) {
      delete [] (static_cast<::PlotUtils::weightZExp*>(p));
   }
   static void destruct_PlotUtilscLcLweightZExp(void *p) {
      typedef ::PlotUtils::weightZExp current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::weightZExp

namespace ROOT {
   // Wrappers around operator new
   static void *new_PlotUtilscLcLTargetUtils(void *p) {
      return  p ? ::new((::ROOT::Internal::TOperatorNewHelper*)p) ::PlotUtils::TargetUtils : new ::PlotUtils::TargetUtils;
   }
   static void *newArray_PlotUtilscLcLTargetUtils(Long_t nElements, void *p) {
      return p ? ::new((::ROOT::Internal::TOperatorNewHelper*)p) ::PlotUtils::TargetUtils[nElements] : new ::PlotUtils::TargetUtils[nElements];
   }
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLTargetUtils(void *p) {
      delete (static_cast<::PlotUtils::TargetUtils*>(p));
   }
   static void deleteArray_PlotUtilscLcLTargetUtils(void *p) {
      delete [] (static_cast<::PlotUtils::TargetUtils*>(p));
   }
   static void destruct_PlotUtilscLcLTargetUtils(void *p) {
      typedef ::PlotUtils::TargetUtils current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::TargetUtils

namespace ROOT {
   // Wrappers around operator new
   static void *new_PlotUtilscLcLMinervaUniverse(void *p) {
      return  p ? ::new((::ROOT::Internal::TOperatorNewHelper*)p) ::PlotUtils::MinervaUniverse : new ::PlotUtils::MinervaUniverse;
   }
   static void *newArray_PlotUtilscLcLMinervaUniverse(Long_t nElements, void *p) {
      return p ? ::new((::ROOT::Internal::TOperatorNewHelper*)p) ::PlotUtils::MinervaUniverse[nElements] : new ::PlotUtils::MinervaUniverse[nElements];
   }
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLMinervaUniverse(void *p) {
      delete (static_cast<::PlotUtils::MinervaUniverse*>(p));
   }
   static void deleteArray_PlotUtilscLcLMinervaUniverse(void *p) {
      delete [] (static_cast<::PlotUtils::MinervaUniverse*>(p));
   }
   static void destruct_PlotUtilscLcLMinervaUniverse(void *p) {
      typedef ::PlotUtils::MinervaUniverse current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::MinervaUniverse

namespace ROOT {
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLHyperDimLinearizer(void *p) {
      delete (static_cast<::PlotUtils::HyperDimLinearizer*>(p));
   }
   static void deleteArray_PlotUtilscLcLHyperDimLinearizer(void *p) {
      delete [] (static_cast<::PlotUtils::HyperDimLinearizer*>(p));
   }
   static void destruct_PlotUtilscLcLHyperDimLinearizer(void *p) {
      typedef ::PlotUtils::HyperDimLinearizer current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::HyperDimLinearizer

namespace ROOT {
   // Wrappers around operator new
   static void *new_PlotUtilscLcLPOTCounter(void *p) {
      return  p ? ::new((::ROOT::Internal::TOperatorNewHelper*)p) ::PlotUtils::POTCounter : new ::PlotUtils::POTCounter;
   }
   static void *newArray_PlotUtilscLcLPOTCounter(Long_t nElements, void *p) {
      return p ? ::new((::ROOT::Internal::TOperatorNewHelper*)p) ::PlotUtils::POTCounter[nElements] : new ::PlotUtils::POTCounter[nElements];
   }
   // Wrapper around operator delete
   static void delete_PlotUtilscLcLPOTCounter(void *p) {
      delete (static_cast<::PlotUtils::POTCounter*>(p));
   }
   static void deleteArray_PlotUtilscLcLPOTCounter(void *p) {
      delete [] (static_cast<::PlotUtils::POTCounter*>(p));
   }
   static void destruct_PlotUtilscLcLPOTCounter(void *p) {
      typedef ::PlotUtils::POTCounter current_t;
      (static_cast<current_t*>(p))->~current_t();
   }
} // end of namespace ROOT for class ::PlotUtils::POTCounter

namespace {
  void TriggerDictionaryInitialization_MATmIMINERvA_Impl() {
    static const char* headers[] = {
"0",
nullptr
    };
    static const char* includePaths[] = {
nullptr
    };
    static const char* fwdDeclCode = R"DICTFWDDCLS(
#line 1 "MATmIMINERvA dictionary forward declarations' payload"
#pragma clang diagnostic ignored "-Wkeyword-compat"
#pragma clang diagnostic ignored "-Wignored-attributes"
#pragma clang diagnostic ignored "-Wreturn-type-c-linkage"
extern int __Cling_AutoLoading_Map;
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$weightRPA.h")))  weightRPA;}
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$weight_2p2h.h")))  weight_2p2h;}
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$weightLowQ2Pi.h")))  weightLowQ2Pi;}
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$weightDIS.h")))  weightDIS;}
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$weightZExp.h")))  weightZExp;}
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$utilities/TargetUtils.h")))  __attribute__((annotate("$clingAutoload$MinervaUniverse.h")))  TargetUtils;}
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$MinervaUniverse.h")))  MinervaUniverse;}
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$HyperDimLinearizer.h")))  HyperDimLinearizer;}
namespace PlotUtils{class __attribute__((annotate("$clingAutoload$POTCounter.h")))  POTCounter;}
)DICTFWDDCLS";
    static const char* payloadCode = R"DICTPAYLOAD(
#line 1 "MATmIMINERvA dictionary payload"

#ifndef __GCC_XML__
  #define __GCC_XML__ 1
#endif
#ifndef NCINTEX
  #define NCINTEX 1
#endif
#ifndef FORM
  #define FORM 1
#endif
#ifndef MNVROOT6
  #define MNVROOT6 1
#endif
#ifndef PLOTUTILS_STANDALONE
  #define PLOTUTILS_STANDALONE 1
#endif
#ifndef BUILD_SHARED_LIBS
  #define BUILD_SHARED_LIBS OFF
#endif

#define _BACKWARD_BACKWARD_WARNING_H
// Inline headers
#ifndef MATMINERVADICT_H
#define MATMINERVADICT_H 1

// Include files for PlotUtils dictionary.

/** @file PlotUtilsDict.h
 *
 *
 *  @author Jeremy Wolcott <jwolcott@fnal.gov>
 *  @date   2012-11-25
 */
// ============================================================================
// PlotUtils
// ============================================================================

// here we need to include all the header files
// for the classes we want to make dictionaries of

#include <vector>

// PlotUtils weight classes
#include "weightRPA.h"
#include "weight_2p2h.h"
#include "weightLowQ2Pi.h"
#include "weightDIS.h"
#include "weightZExp.h"

//PlotUtils systematic universes classes (new sys framework)
#include "MinervaUniverse.h"
#include "GenieSystematics.h"
#include "GeantHadronSystematics.h"
#include "MnvTuneSystematics.h"
#include "MinosEfficiencySystematics.h"
#include "MuonSystematics.h"
#include "MuonResolutionSystematics.h"
#include "MichelSystematics.h"
#include "AngleSystematics.h"
#include "ResponseSystematics.h"
#include "HyperDimLinearizer.h"

//Utils
#include "TargetUtils.h"
#include "POTCounter.h"


//TODO: Do I need this?
//#include "ErrorHandler.h"

// this garbage is necessary so that gccxml is able to create dictionaries for these custom containers
// (since it otherwise doesn't know which specific version of these templated classes to instantiate)
// see: http://root.cern.ch/root/roottalk/roottalk10/0035.html
// somehow std::map<>s seem to be instantiated somewhere else, so explicit instantiation is not necessary?
#ifdef __GCCXML__

// Use extern keyword because these functions are instantiated in FluxReweighter.cxx already

#endif
#endif // MATMINERVADICT_H

#undef  _BACKWARD_BACKWARD_WARNING_H
)DICTPAYLOAD";
    static const char* classesHeaders[] = {
"PlotUtils::HyperDimLinearizer", payloadCode, "@",
"PlotUtils::MinervaUniverse", payloadCode, "@",
"PlotUtils::POTCounter", payloadCode, "@",
"PlotUtils::TargetUtils", payloadCode, "@",
"PlotUtils::weightDIS", payloadCode, "@",
"PlotUtils::weightLowQ2Pi", payloadCode, "@",
"PlotUtils::weightRPA", payloadCode, "@",
"PlotUtils::weightZExp", payloadCode, "@",
"PlotUtils::weight_2p2h", payloadCode, "@",
nullptr
};
    static bool isInitialized = false;
    if (!isInitialized) {
      TROOT::RegisterModule("MAT-MINERvA",
        headers, includePaths, payloadCode, fwdDeclCode,
        TriggerDictionaryInitialization_MATmIMINERvA_Impl, {}, classesHeaders, /*hasCxxModule*/false);
      isInitialized = true;
    }
  }
  static struct DictInit {
    DictInit() {
      TriggerDictionaryInitialization_MATmIMINERvA_Impl();
    }
  } __TheDictionaryInitializer;
}
void TriggerDictionaryInitialization_MATmIMINERvA() {
  TriggerDictionaryInitialization_MATmIMINERvA_Impl();
}
