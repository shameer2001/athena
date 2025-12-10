/*
  Copyright (C) 2002-2025 CERN for the benefit of the ATLAS collaboration
*/

#include "FatrasTool.h"
#include "Fatras.h"


FatrasTool::FatrasTool(const std::string& type, const std::string& name, const IInterface *parent)
: FastSimulationBase(type, name, parent)
{
}

G4VFastSimulationModel* FatrasTool::makeFastSimModel()
{
  ATH_MSG_DEBUG("Initializing Fast Sim Model Fatras");

  // Create the Fatras fast simulation model
  return new Fatras(name(), getRegion(), m_doG4Transport, this);
}
