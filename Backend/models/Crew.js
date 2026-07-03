const mongoose = require('mongoose');

const crewSchema = new mongoose.Schema({
  crewName: { type: String, required: true },
  employeeId: { type: String, required: true, unique: true },
  email: { type: String, required: true, unique: true },
  phone: { type: String, required: true },
  gender: { type: String, required: true },
  experience: { type: Number, default: 0 },
  languagesKnown: { type: String, required: true },
  baseAirport: { type: String, required: true },
  emergencyContact: { type: String, required: true },
  assignedFlights: [{
    flightId: { type: mongoose.Schema.Types.ObjectId, ref: 'Flight' },
    position: { type: String, default: 'Cabin Crew' }
  }],
  status: {
    type: String,
    enum: ['Available', 'Assigned', 'On Flight', 'Off Duty'],
    default: 'Available'
  },
  profilePhoto: { type: String }
}, { timestamps: true });

module.exports = mongoose.model('Crew', crewSchema);
