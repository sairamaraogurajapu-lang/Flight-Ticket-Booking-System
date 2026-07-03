const express = require('express');
const router = express.Router();
const crewController = require('../controllers/crewController');

router.post('/', crewController.registerCrew);
router.get('/', crewController.getCrews);
router.get('/me', crewController.getCrewMe);
router.get('/:id', crewController.getCrewById);
router.put('/:id', crewController.updateCrew);
router.delete('/:id', crewController.deleteCrew);

router.post('/:id/assign/:flightId', crewController.assignCrew);
router.post('/:id/remove/:flightId', crewController.removeCrew);
router.get('/:id/flights', crewController.getAssignedFlights);
router.get('/flights/:flightId/checklist', crewController.getChecklist);
router.put('/flights/:flightId/checklist', crewController.updateChecklist);
router.get('/flights/:flightId/manifest', crewController.getPassengerManifest);
router.post('/:id/emergency', crewController.reportEmergency);
router.get('/:id/dashboard-summary', crewController.getDashboardSummary);
router.get('/:id/notifications', crewController.getNotifications);
router.post('/notifications/:notificationId/read', crewController.markNotificationRead);

module.exports = router;
