const express = require('express');
const cors = require('cors');
const pilotRoutes = require('./app/routers/pilotRoutes');
const crewRoutes = require('./routes/crewRoutes');

const app = express();

app.use(cors());
app.use(express.json());

// Register pilot and crew routes
app.use('/api/pilot', pilotRoutes);
app.use('/api/crew', crewRoutes);

app.get('/health', (req, res) => {
  res.json({ status: 'healthy', project: 'Flight Booking System API' });
});

module.exports = app;
