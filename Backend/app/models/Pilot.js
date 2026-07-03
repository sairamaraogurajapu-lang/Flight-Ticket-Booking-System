const mongoose = require('mongoose');

const pilotSchema = new mongoose.Schema({
  pilotName: { type: String, required: true },
  employeeId: { type: String, required: true, unique: true },
  email: { type: String, required: true, unique: true },
  phone: { type: String, required: true },
  licenseNumber: { type: String, required: true },
  experience: { type: Number, default: 0 },
  airlineName: { type: String, required: true },
  baseAirport: { type: String, required: true },
  assignedFlights: [{ type: mongoose.Schema.Types.ObjectId, ref: 'Flight' }],
  status: {
    type: String,
    enum: ['Available', 'Assigned', 'Flying', 'Landing', 'Off Duty'],
    default: 'Available'
  },
  profilePhoto: { type: String },
}, { timestamps: true });

module.exports = mongoose.model('Pilot', pilotSchema);
