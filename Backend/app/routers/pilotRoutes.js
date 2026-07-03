const express = require('express');
const router = express.Router();
const pilotController = require('../controllers/pilotController');

router.post('/', pilotController.createPilot);
router.get('/', pilotController.getPilots);
router.get('/:id', pilotController.getPilotById);
router.put('/:id', pilotController.updatePilot);
router.delete('/:id', pilotController.deletePilot);

router.post('/:id/assign-flight', pilotController.assignFlight);
router.post('/:id/remove-flight', pilotController.removeFlight);
router.get('/:id/assigned-flights', pilotController.getAssignedFlights);
router.put('/flights/:flightId/status', pilotController.updateFlightStatus);
router.post('/flights/:flightId/log', pilotController.submitFlightLog);
router.get('/:id/dashboard-summary', pilotController.getDashboardSummary);
router.post('/:id/emergency', pilotController.reportEmergency);

module.exports = router;
