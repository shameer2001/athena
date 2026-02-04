/*
  Copyright (C) 2002-2025 CERN for the benefit of the ATLAS collaboration
*/

// Header include
#include "FatrasG4.h"


// Geant4 particle includes
#include "G4Gamma.hh"
#include "G4Electron.hh"
#include "G4Positron.hh"
#include "G4PionPlus.hh"
#include "G4PionMinus.hh"

//Geant4
#include "G4ParticleTable.hh"
#include "Randomize.hh"

// HepMCHelpers include
#include "TruthUtils/HepMCHelpers.h"

// G4 sensitive detector includes
#include "G4SDManager.hh"

#define FATRASG4_DEBUG


FatrasG4::FatrasG4(const std::string& name,
                         G4Region* region,
                         bool doG4Transport,
                         FatrasG4Tool * /*FatrasG4Tool*/)

: G4VFastSimulationModel(name, region),
  m_doG4Transport(doG4Transport)
{
}

G4bool FatrasG4::IsApplicable(const G4ParticleDefinition& particleType)
{
  // Check whether we can simulate the particle with FatrasG4
  bool isPhoton   = &particleType == G4Gamma::GammaDefinition();
  bool isElectron = &particleType == G4Electron::ElectronDefinition();
  bool isPositron = &particleType == G4Positron::PositronDefinition();
  bool isHadron   = MC::isHadron(particleType.GetPDGEncoding());

  // FatrasG4 is applicable if it is photon, electron, positron or any hadron
  bool isApplicable = isPhoton || isElectron || isPositron || isHadron;

  #ifdef FATRASG4_DEBUG
    const std::string pName = particleType.GetParticleName();
    G4cout<< "[FatrasG4::IsApplicable] Got " << pName <<G4endl;
    if(isApplicable) G4cout<<"[FatrasG4::IsApplicable] APPLICABLE"<<G4endl;
    else G4cout<<"[FatrasG4::IsApplicable] NOT APPLICABLE"<<G4endl;
  #endif


  return isApplicable;
}

G4bool FatrasG4::ModelTrigger(const G4FastTrack& fastTrack)
{

  #ifdef FATRASG4_DEBUG
    G4cout<<"[FatrasG4::ModelTrigger] Got particle with "                                                      <<"\n"
                                    <<" pdg=" <<fastTrack.GetPrimaryTrack() -> GetDefinition()->GetPDGEncoding()  <<"\n"
                                    <<" Ekin="<<fastTrack.GetPrimaryTrack() -> GetKineticEnergy()                 <<"\n"
                                    <<" p="   <<fastTrack.GetPrimaryTrack() -> GetMomentum().mag()                <<"\n"
                                    <<" x="   <<fastTrack.GetPrimaryTrack() -> GetPosition().x()                  <<"\n"
                                    <<" y="   <<fastTrack.GetPrimaryTrack() -> GetPosition().y()                  <<"\n"
                                    <<" z="   <<fastTrack.GetPrimaryTrack() -> GetPosition().z()                  <<"\n"
                                    <<" r="   <<fastTrack.GetPrimaryTrack() -> GetPosition().perp()               <<"\n"
                                    <<" eta=" <<fastTrack.GetPrimaryTrack() -> GetMomentum().eta()                <<"\n"
                                    <<" phi=" <<fastTrack.GetPrimaryTrack() -> GetMomentum().phi()                <<"\n"
                                    <<G4endl;
  #endif


  // Simulate particles below 50 keV with Geant4 to have same config as ISF implementation 
  if (fastTrack.GetPrimaryTrack() -> GetKineticEnergy() < 0.05) {
      #ifdef FATRASG4_DEBUG
        G4cout<<"[FatrasG4::ModelTrigger] Particle below 50 keV threshold. Passing to G4. "<<G4endl;
      #endif
    return false;
  }
  
  // Set minimum kinetic energy of pions and other hadrons required to be passed to FatrasG4
  float minEkinPions = 200;
  float minEkinOtherHadrons = 400;

  // Get particle definition 
  const G4ParticleDefinition * G4Particle = fastTrack.GetPrimaryTrack() -> GetDefinition();
  // Get particle kinetic energy
  const float Ekin = fastTrack.GetPrimaryTrack() -> GetKineticEnergy();
  
  // Check particle type
  bool isPhoton    = G4Particle == G4Gamma::Definition();
  bool isElectron  = G4Particle == G4Electron::Definition();
  bool isPositron  = G4Particle == G4Positron::Definition();
  bool isPionPlus  = G4Particle == G4PionPlus::Definition();
  bool isPionMinus = G4Particle == G4PionMinus::Definition();

  // Pass all photons, electrons and positrons to FatrasG4
  if (isPhoton || isElectron || isPositron){
    #ifdef FATRASG4_DEBUG
      G4cout<<"[FatrasG4::ModelTrigger] Photons, electrons or positron. Model triggered."<<G4endl;
    #endif
    return true;
  }

  // Require minimum kinetic energy of pions needed to be passed to Fatras
  if (isPionPlus || isPionMinus){
    bool passMinEkinPions = Ekin > minEkinPions;
    
    #ifdef FATRASG4_DEBUG
      if(passMinEkinPions) G4cout<<"[FatrasG4::ModelTrigger] Model triggered"<<G4endl;
      else G4cout<<"[FatrasG4::ModelTrigger] Pion with Ekin="<<Ekin<<" below the minimum "<<minEkinPions<<" MeV threshold. Model not triggered."<<G4endl;
    #endif

    return passMinEkinPions;
  
  }

  // Require minimum kinetic energy of other hadrons needed to be passed to Fatras
  bool passMinEkinOtherHadrons = Ekin > minEkinOtherHadrons;

  #ifdef FATRASG4_DEBUG
    if(passMinEkinOtherHadrons) G4cout<<"[FatrasG4::ModelTrigger] Model triggered"<<G4endl;
    else G4cout<<"[FatrasG4::ModelTrigger] Other hadron with Ekin="<<Ekin<<" below the minimum "<<minEkinOtherHadrons<<" MeV threshold. Model not triggered."<<G4endl;
  #endif

  return passMinEkinOtherHadrons;
}

void FatrasG4::DoIt(const G4FastTrack& fastTrack, G4FastStep& fastStep)
{
    // VERY trivial  DoIt method to get things work
    // Get Geant4 primary track
    const G4Track * G4PrimaryTrack = fastTrack.GetPrimaryTrack();
    // Get Geant4 particle definition
    const G4ParticleDefinition * G4Particle = G4PrimaryTrack -> GetDefinition();
    // Get Geant4 particle pdgID
    signed int pdgID = G4Particle -> GetPDGEncoding();
    //Just kill primary tracks with kinetic energy below 10MeV
    if(G4PrimaryTrack -> GetKineticEnergy() < 10){
      #ifdef FATRASG4_DEBUG
        G4cout<<"[FatrasG4::DoIt] Killing particle with Ekin: " << G4PrimaryTrack -> GetKineticEnergy() <<" MeV. Below the 10 MeV threshold"<<G4endl;
      #endif
      fastStep.KillPrimaryTrack();
      return;
    }

    //else
    //{
    //    #ifdef FATRASG4_DEBUG
    //    G4cout<<"[FatrasG4::DoIt] Killing particle with Ekin: " << G4PrimaryTrack -> GetKineticEnergy() <<" MeV. Above the 10 MeV threshold"<<G4endl;
    //    #endif
    //    fastStep.KillPrimaryTrack();
    //    return;  
    //}
    
    
    // Perform the actual Fatras simulation
    // TO BE IMPLEMENTED
//  if(m_FatrasSvc->simulate(simState, &truthState, &extrapolState).isFailure()){
//    G4Exception("FatrasSvc", "FailedSimulationCall", FatalException, "FatrasSvc: Simulation call failed.");
//    abort(); 
//  }
//  #ifdef FATRAS_DEBUG
//    G4cout<<"[Fatras::DoIt] pdgID of G4PrimaryTrack: " << pdgID << G4endl;
//    G4cout<<"[Fatras::DoIt] Energy returned: " << simState.E() << G4endl;
//    G4cout<<"[Fatras::DoIt] Energy fraction for layer: " << G4endl;
//    for (int s = 0; s < 24; s++) G4cout<<"[Fatras::DoIt]   Sampling " << s << " energy " << simState.E(s) << G4endl;
//  #endif
//
//  // Finally kill the primary track after all simulation steps done
//  fastStep.KillPrimaryTrack();
//  fastStep.ProposePrimaryTrackPathLength(0.0);
    
}

