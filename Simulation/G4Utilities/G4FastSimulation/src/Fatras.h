/*
  Copyright (C) 2002-2025 CERN for the benefit of the ATLAS collaboration
*/

#ifndef G4FASTSIMULATION_FATRAS_H
#define G4FASTSIMULATION_FATRAS_H

// Service handle to define smart pointer to Fatras parametrisation service
#include "GaudiKernel/ServiceHandle.h"
// Geant4 fast simulation base class
#include "G4VFastSimulationModel.hh"

// Fatras tool
#include "FatrasTool.h"


//class CaloCellContainerSD;
class G4FieldTrack;
class G4SafetyHelper;

class Fatras: public G4VFastSimulationModel
{
 public:

    
  Fatras(const std::string& name,
                G4Region* region,
                bool doG4Transport,
                FatrasTool * FatrasTool);
  ~Fatras() {}

  G4bool IsApplicable(const G4ParticleDefinition&) override final;
  void DoIt(const G4FastTrack&, G4FastStep&) override final;

  /** Determines the applicability of the fast sim model to this particular track.
  Checks that geometric location, energy, and particle type are within bounds.  Also checks for
  containment of the particle's shower within a specific detector region. **/
  G4bool ModelTrigger(const G4FastTrack &) override final;

//  /** Check if the particle is located at the proper ID-Calo parametrization boundary and is travelling outwards from the ID to the CALO **/
//  G4bool passedIDCaloBoundary(const G4FastTrack& fastTrack);
  
 private:

  // Boolean flag to enable Geant4 transportation
  bool m_doG4Transport;

};

#endif //G4FASTSIMULATION_FATRAS_H

