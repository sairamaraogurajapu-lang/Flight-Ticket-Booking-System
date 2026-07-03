const Crew = require('../models/Crew');

exports.createCrew = async (crewData) => {
  const crew = new Crew(crewData);
  return await crew.save();
};

exports.getCrews = async () => {
  return await Crew.find({});
};

exports.getCrewByEmail = async (email) => {
  return await Crew.findOne({ email });
};

exports.getCrewById = async (id) => {
  return await Crew.findById(id);
};

exports.updateCrew = async (id, updateData) => {
  return await Crew.findByIdAndUpdate(id, updateData, { new: true });
};

exports.deleteCrew = async (id) => {
  return await Crew.findByIdAndDelete(id);
};

exports.assignCrew = async (crewId, flightId, position) => {
  const crew = await Crew.findById(crewId);
  if (!crew) throw new Error('Crew not found');
  if (!crew.assignedFlights.some(f => f.flightId.toString() === flightId.toString())) {
    crew.assignedFlights.push({ flightId, position });
    crew.status = 'Assigned';
    await crew.save();
  }
  return { message: 'Crew member assigned successfully', crew };
};

exports.removeCrew = async (crewId, flightId) => {
  const crew = await Crew.findById(crewId);
  if (!crew) throw new Error('Crew not found');
  crew.assignedFlights = crew.assignedFlights.filter(f => f.flightId.toString() !== flightId.toString());
  if (crew.assignedFlights.length === 0) {
    crew.status = 'Available';
  }
  await crew.save();
  return { message: 'Crew member removed successfully', crew };
};

exports.getAssignedFlights = async (crewId) => {
  const crew = await Crew.findById(crewId).populate('assignedFlights.flightId');
  if (!crew) throw new Error('Crew not found');
  return crew.assignedFlights;
};

exports.getChecklist = async (flightId) => {
  return {
    flightId,
    cabin_ready: false,
    safety_checked: false,
    doors_closed: false,
    passengers_boarded: false,
    seatbelts_verified: false,
    announcement_done: false
  };
};

exports.updateChecklist = async (flightId, checklistData) => {
  return { flightId, ...checklistData, updatedAt: new Date() };
};

exports.getPassengerManifest = async (flightId) => {
  return [];
};

exports.reportEmergency = async (crewId, emergencyData) => {
  return { crewId, ...emergencyData, status: 'Declared', reportedAt: new Date() };
};

exports.getDashboardSummary = async (crewId) => {
  const crew = await Crew.findById(crewId);
  if (!crew) throw new Error('Crew not found');
  
  return {
    crew_profile: crew,
    today_flights: 0,
    upcoming_flights: crew.assignedFlights.length,
    completed_flights: 0,
    total_flying_hours: crew.experience * 80,
    current_status: crew.status,
    meal_summary: {},
    medical_alerts: {},
    notifications: []
  };
};

exports.getNotifications = async (crewId) => {
  return [];
};

exports.markNotificationRead = async (notificationId) => {
  return { id: notificationId, read: true };
};
