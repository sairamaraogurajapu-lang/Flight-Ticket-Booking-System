const crewService = require('../services/crewService');

exports.registerCrew = async (req, res) => {
  try {
    const crew = await crewService.createCrew(req.body);
    res.status(201).json(crew);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getCrews = async (req, res) => {
  try {
    const crews = await crewService.getCrews();
    res.status(200).json(crews);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getCrewMe = async (req, res) => {
  try {
    const crew = await crewService.getCrewByEmail(req.user?.email || 'crew@flight.com');
    res.status(200).json(crew);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getCrewById = async (req, res) => {
  try {
    const crew = await crewService.getCrewById(req.params.id);
    if (!crew) return res.status(404).json({ error: 'Crew not found' });
    res.status(200).json(crew);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.updateCrew = async (req, res) => {
  try {
    const crew = await crewService.updateCrew(req.params.id, req.body);
    if (!crew) return res.status(404).json({ error: 'Crew not found' });
    res.status(200).json(crew);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.deleteCrew = async (req, res) => {
  try {
    const crew = await crewService.deleteCrew(req.params.id);
    if (!crew) return res.status(404).json({ error: 'Crew not found' });
    res.status(200).json({ message: 'Crew member deleted successfully' });
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.assignCrew = async (req, res) => {
  try {
    const result = await crewService.assignCrew(req.params.id, req.params.flightId, req.query.position || req.body.position);
    res.status(200).json(result);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.removeCrew = async (req, res) => {
  try {
    const result = await crewService.removeCrew(req.params.id, req.params.flightId);
    res.status(200).json(result);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getAssignedFlights = async (req, res) => {
  try {
    const flights = await crewService.getAssignedFlights(req.params.id);
    res.status(200).json(flights);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getChecklist = async (req, res) => {
  try {
    const checklist = await crewService.getChecklist(req.params.flightId);
    res.status(200).json(checklist);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.updateChecklist = async (req, res) => {
  try {
    const checklist = await crewService.updateChecklist(req.params.flightId, req.body);
    res.status(200).json(checklist);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getPassengerManifest = async (req, res) => {
  try {
    const manifest = await crewService.getPassengerManifest(req.params.flightId);
    res.status(200).json(manifest);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.reportEmergency = async (req, res) => {
  try {
    const log = await crewService.reportEmergency(req.params.id, req.body);
    res.status(201).json(log);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getDashboardSummary = async (req, res) => {
  try {
    const summary = await crewService.getDashboardSummary(req.params.id);
    res.status(200).json(summary);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.getNotifications = async (req, res) => {
  try {
    const notifs = await crewService.getNotifications(req.params.id);
    res.status(200).json(notifs);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};

exports.markNotificationRead = async (req, res) => {
  try {
    const notif = await crewService.markNotificationRead(req.params.notificationId);
    res.status(200).json(notif);
  } catch (error) {
    res.status(500).json({ error: error.message });
  }
};
