const Pilot = require('../models/Pilot');

class PilotService {
  async createPilot(data) {
    const pilot = new Pilot(data);
    return await pilot.save();
  }

  async getPilots() {
    return await Pilot.find().populate('assignedFlights');
  }

  async getPilotById(id) {
    return await Pilot.findById(id).populate('assignedFlights');
  }

  async updatePilot(id, data) {
    return await Pilot.findByIdAndUpdate(id, data, { new: true });
  }

  async deletePilot(id) {
    return await Pilot.findByIdAndDelete(id);
  }

  async assignFlight(pilotId, flightId) {
    return await Pilot.findByIdAndUpdate(
      pilotId,
      { $addToSet: { assignedFlights: flightId }, status: 'Assigned' },
      { new: true }
    );
  }

  async removeFlight(pilotId, flightId) {
    const pilot = await Pilot.findById(pilotId);
    if (!pilot) throw new Error('Pilot not found');
    pilot.assignedFlights = pilot.assignedFlights.filter(id => id.toString() !== flightId);
    if (pilot.assignedFlights.length === 0) {
      pilot.status = 'Available';
    }
    return await pilot.save();
  }

  async getAssignedFlights(pilotId) {
    const pilot = await Pilot.findById(pilotId).populate('assignedFlights');
    return pilot ? pilot.assignedFlights : [];
  }

  async updateFlightStatus(flightId, status) {
    return { flightId, status };
  }

  async submitFlightLog(flightId, logData) {
    return { flightId, ...logData };
  }

  async getDashboardSummary(pilotId) {
    const pilot = await Pilot.findById(pilotId).populate('assignedFlights');
    if (!pilot) throw new Error('Pilot not found');
    
    return {
      pilotProfile: pilot,
      todayFlights: pilot.assignedFlights,
      upcomingFlights: [],
      completedFlights: [],
      totalFlyingHours: 120,
      flightStatus: 'Cruising',
      notifications: [],
      weatherAlerts: {},
      passengerCount: 150
    };
  }

  async reportEmergency(pilotId, emergencyData) {
    return { pilotId, ...emergencyData, reportedAt: new Date() };
  }
}

module.exports = new PilotService();
