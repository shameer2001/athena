/*
  Copyright (C) 2002-2025 CERN for the benefit of the ATLAS collaboration
*/

#ifndef G4FASTSIMULATION_FATRASTOOL_H
#define G4FASTSIMULATION_FATRASTOOL_H

/* Fast simulation base include */
#include "G4AtlasTools/FastSimulationBase.h"

class G4VFastSimulationModel;

class FatrasTool: public FastSimulationBase
{
 public:

  FatrasTool(const std::string& type, const std::string& name, const IInterface *parent);   //!< Default constructor

protected:
  /** Method to make the actual fast simulation model itself, which
   will be owned by the tool.  Must be implemented in all concrete
   base classes. */
  virtual G4VFastSimulationModel* makeFastSimModel() override final;  
 
 private:
  
  // Fatras service 
  //ServiceHandle<ISF::IFatrasParamSvc> m_FatrasSvc{this, "ISF_FatrasSvc", "ISF_FatrasSvc"};
  // Fatras transportation tool
  //PublicToolHandle<IFatrasTransportation> m_FatrasTransportation{this, "FatrasTransportation", "FatrasTransportation", ""};
  // Fatras extrapolation tool
  //PublicToolHandle<IFatrasExtrapolation> m_FatrasExtrapolation{this, "FatrasExtrapolation", "FatrasExtrapolation", ""};
  // Geant4 transportation tool
  //PublicToolHandle<IG4CaloTransportTool> m_G4TransportTool{this, "G4TransportTool", "G4TransportTool", ""};
  //PublicToolHandle<IG4CaloTransportTool> m_G4TransportTool{this, "G4TransportTool", "G4TransportTool", ""};


  // Flag to enable G4 transportation
  Gaudi::Property<bool> m_doG4Transport{this, "doG4Transport", false, "Flag to enable G4 transportation"};
};

#endif //G4FASTSIMULATION_FATRASTOOL_H
