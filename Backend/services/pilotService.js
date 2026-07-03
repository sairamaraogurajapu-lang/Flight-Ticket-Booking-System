const Pilot = require('../models/Pilot');

exports.createPilot = async (pilotData) => {
  const pilot = new Pilot(pilotData);
  return await pilot.save();
};

exports.getPilots = async () => {
  return await Pilot.find({});
};

exports.getPilotById = async (id) => {
  return await Pilot.findById(id);
};

exports.updatePilot = async (id, updateData) => {
  return await Pilot.findByIdAndUpdate(id, updateData, { new: true });
};

exports.deletePilot = async (id) => {
  return await Pilot.findByIdAndDelete(id);
};

exports.assignFlight = async (pilotId, flightId) => {
  const pilot = await Pilot.findById(pilotId);
  if (!pilot) throw new Error('Pilot not found');
  if (!pilot.assignedFlights.includes(flightId)) {
    pilot.assignedFlights.push(flightId);
    pilot.status = 'Assigned';
    await pilot.save();
  }
  return { message: 'Flight assigned successfully', pilot };
};

exports.removeFlight = async (pilotId, flightId) => {
  const pilot = await Pilot.findById(pilotId);
  if (!pilot) throw new Error('Pilot not found');
  pilot.assignedFlights = pilot.assignedFlights.filter(id => id.toString() !== flightId.toString());
  if (pilot.assignedFlights.length === 0) {
    pilot.status = 'Available';
  }
  await pilot.save();
  return { message: 'Flight removed successfully', pilot };
};

exports.getAssignedFlights = async (pilotId) => {
  const pilot = await Pilot.findById(pilotId).populate('assignedFlights');
  if (!pilot) throw new Error('Pilot not found');
  return pilot.assignedFlights;
};

exports.updateFlightStatus = async (flightId, status) => {
  // If Flight model exists, we update it here
  return { flightId, status, message: 'Flight status updated successfully' };
};

exports.submitFlightLog = async (flightId, logData) => {
  return { flightId, ...logData, createdAt: new Date() };
};

exports.getDashboardSummary = async (pilotId) => {
  const pilot = await Pilot.findById(pilotId);
  if (!pilot) throw new Error('Pilot not found');
  
  return {
    pilot_profile: pilot,
    total_flying_hours: pilot.experience * 100, // mock calculation
    today_flights: 0,
    upcoming_flights: pilot.assignedFlights.length,
    completed_flights: 0,
    notifications: [],
    weather_alert: {
      weather_delay_risk: 'Low',
      weather_recommendation: 'Clear skies. Recommended to proceed.'
    },
    passenger_summary: {
      wheelchair_count: 0,
      infant_count: 0,
      vip_count: 0,
      senior_count: 0,
      medical_count: 0
    }
  };
};

exports.reportEmergency = async (pilotId, emergencyData) => {
  return { pilotId, ...emergencyData, status: 'Declared', reportedAt: new Date() };
};
