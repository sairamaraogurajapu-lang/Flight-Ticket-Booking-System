const pilotService = require('../services/pilotService');

exports.createPilot = async (req, res) => {
  try {
    const pilot = await pilotService.createPilot(req.body);
    res.status(201).json(pilot);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getPilots = async (req, res) => {
  try {
    const pilots = await pilotService.getPilots();
    res.status(200).json(pilots);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getPilotById = async (req, res) => {
  try {
    const pilot = await pilotService.getPilotById(req.params.id);
    if (!pilot) return res.status(404).json({ error: 'Pilot not found' });
    res.status(200).json(pilot);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.updatePilot = async (req, res) => {
  try {
    const pilot = await pilotService.updatePilot(req.params.id, req.body);
    if (!pilot) return res.status(404).json({ error: 'Pilot not found' });
    res.status(200).json(pilot);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.deletePilot = async (req, res) => {
  try {
    const pilot = await pilotService.deletePilot(req.params.id);
    if (!pilot) return res.status(404).json({ error: 'Pilot not found' });
    res.status(200).json({ message: 'Pilot deleted successfully' });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.assignFlight = async (req, res) => {
  try {
    const result = await pilotService.assignFlight(req.params.id, req.body.flightId);
    res.status(200).json(result);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.removeFlight = async (req, res) => {
  try {
    const result = await pilotService.removeFlight(req.params.id, req.body.flightId);
    res.status(200).json(result);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getAssignedFlights = async (req, res) => {
  try {
    const flights = await pilotService.getAssignedFlights(req.params.id);
    res.status(200).json(flights);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.updateFlightStatus = async (req, res) => {
  try {
    const flight = await pilotService.updateFlightStatus(req.params.flightId, req.body.status);
    res.status(200).json(flight);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.submitFlightLog = async (req, res) => {
  try {
    const log = await pilotService.submitFlightLog(req.params.flightId, req.body);
    res.status(201).json(log);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getDashboardSummary = async (req, res) => {
  try {
    const summary = await pilotService.getDashboardSummary(req.params.id);
    res.status(200).json(summary);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.reportEmergency = async (req, res) => {
  try {
    const report = await pilotService.reportEmergency(req.params.id, req.body);
    res.status(201).json(report);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};
